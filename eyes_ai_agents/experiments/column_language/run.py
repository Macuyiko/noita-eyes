"""N68 capability orchestration. Fitting workers never receive synthetic truth."""
import gzip
import hashlib
import itertools
import json
import random
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
import numba
import scipy
import llvmlite
from numba import _helperlib
from scipy.optimize import linear_sum_assignment, _lsap

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.column_language import inputs as inp, engine as e, check as c


def libraries():
    return {'numpy': np.__version__, 'scipy': scipy.__version__, 'numba': numba.__version__,
            'llvmlite': llvmlite.__version__, 'python': sys.version,
            'files': [{'module': m.__name__, 'path': str(Path(m.__file__).resolve()), 'sha256': inp.sha(m.__file__)}
                      for m in (np, scipy, numba, llvmlite, _helperlib, _lsap)]}


def integrity():
    assert inp.sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(raw[name]) for name in inp.NAMES) == inp.LENGTHS


def tiny(i):
    rng = random.Random(inp.seed('tiny', i))
    training = [rng.randrange(5) for _ in range(300)]
    raw = {str(r): [rng.randrange(5) for _ in range(5 + (i + r) % 5)] for r in range(2 + i % 3)}
    groups, lengths = inp.classes(raw)
    x = e.initial(groups, lengths, 5, inp.seed('tiny_start', i))
    t = i % groups.shape[1]
    letters = rng.sample(range(5), int(groups[:, t].max()) + 1)
    return training, raw, groups, lengths, x, t, letters


def preflight():
    path = ROOT / 'results/column_language_preflight.json'
    model_path = ROOT / 'results/column_language_model.npz'
    assert not path.exists() and not model_path.exists()
    integrity()
    holmes, book = inp.source('holmes'), inp.source('frankenstein')
    assert holmes.tolist() == c.source('holmes') and book.tolist() == c.source('frankenstein')
    training = holmes[:len(holmes) * 7 // 10]
    lp, offsets = inp.model(training)
    scalar_lp, scalar_offsets = c.model(training.tolist(), 26)
    assert np.array_equal(offsets, scalar_offsets) and np.allclose(lp, scalar_lp, rtol=0, atol=2e-14)
    for order in range(4):
        block = lp[offsets[order]:offsets[order] + 26 ** (order + 1)].reshape(-1, 26)
        assert np.max(abs(np.exp(block).sum(axis=1) - 1)) < 1e-12
    result = {'cache_fixtures': [], 'assignment_fixtures': [], 'short_replays': [],
              'negative_fixtures': c.negatives(), 'relaxation_boundary': c.relaxation_boundary(),
              'model_weights': len(lp), 'model_rows': sum(26 ** k for k in range(4)), 'training_letters': len(training)}
    for i in range(128):
        values, raw, g, lengths, x, t, letters = tiny(i)
        expected = c.tiny(i)
        assert values == expected[0] and raw == expected[1] and np.array_equal(x, expected[4])
        small_lp, small_offsets = inp.model(np.array(values, dtype=np.int64), 5)
        ids = e.indices(x, lengths, 5)
        assert np.array_equal(ids, c.literal_indices(x, lengths, 5))
        weights = e.weights(x, ids, g, lengths, t, small_lp, small_offsets, 5)
        assert np.allclose(weights, c.weights(x, g, lengths, t, small_lp, small_offsets, 5), rtol=0, atol=1e-9)
        original = x.copy()
        e.apply(x, ids, g, lengths, t, np.array(letters), 5)
        assert np.array_equal(ids, c.literal_indices(x, lengths, 5))
        assert abs(e.score_ids(ids, lengths, small_lp, small_offsets) - c.score(x, lengths, small_lp, small_offsets, 5)) < 1e-9
        c.state_guard(x, g, lengths, 5)
        result['cache_fixtures'].append({'index': i, 'training': values, 'raw': raw, 'state': original.tolist(),
                                         'column': t, 'new_letters': letters, 'weights': weights.tolist(), 'updated_state': x.tolist()})
    for i in range(32):
        values, _, g, lengths, x, t, _ = tiny(i)
        small_lp, small_offsets = inp.model(np.array(values, dtype=np.int64), 5)
        w = e.weights(x, e.indices(x, lengths, 5), g, lengths, t, small_lp, small_offsets, 5)
        u = np.random.RandomState(inp.seed('assignment', i)).random_sample(w.shape)
        objective = w - np.log(-np.log(np.clip(u, 1e-12, 1 - 1e-12)))
        _, assignment = linear_sum_assignment(-objective)
        optimum = max(sum(objective[r, q[r]] for r in range(len(w))) for q in itertools.permutations(range(5), len(w)))
        value = sum(objective[r, col] for r, col in enumerate(assignment))
        assert abs(value - optimum) < 1e-9
        result['assignment_fixtures'].append({'index': i, 'assignment': assignment.tolist(), 'objective': float(value)})
    for i in range(16):
        values, _, g, lengths, _, _, _ = tiny(i)
        small_lp, small_offsets = inp.model(np.array(values, dtype=np.int64), 5)
        starts = np.array([inp.seed('short_start', i, r) for r in range(2)])
        seeds = np.array([inp.seed('short_fit', i, r) for r in range(2)])
        fit = e.fit(g, lengths, small_lp, small_offsets, 5, starts, seeds, sweeps=3)
        data = {'groups': g, 'lengths': lengths, 'logp': small_lp, 'offsets': small_offsets,
                'alphabet': 5, 'start_seeds': starts, 'fit_seeds': seeds}
        c.validate_fit(fit, data, full=False, short_replay=True)
        result['short_replays'].append({'index': i, 'fit': fit})
    try:
        e.fit(np.array([[-1]]), np.array([0]), lp, offsets, 26, [1], [2], sweeps=3)
    except AssertionError:
        pass
    else:
        raise AssertionError('zero-length row accepted')
    np.savez_compressed(model_path, logp=lp, offsets=offsets, alphabet=np.array(26))
    files = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'worker.py', 'check.py', 'run.py')]
    files += [ROOT / name for name in ('data/corpus.json', 'experiments/homophonic_language/resources/en.txt',
              'experiments/reserve_plaintext/resources/frankenstein.txt')]
    files.append(model_path)
    result['hashes'] = {p.relative_to(ROOT).as_posix(): inp.sha(p) for p in files}
    result['libraries'] = libraries()
    assert (result['libraries']['numpy'], result['libraries']['scipy'], result['libraries']['numba']) == ('2.5.4', '1.18.1', '0.68.1')
    result['status'] = 'PASS_EQUALITY_LANGUAGE_KERNEL_AND_RELAXATION_BOUNDARY_PREFLIGHT'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N68 preflight', inp.sha(path), flush=True)


def main():
    path = ROOT / 'results/column_language.json'
    assert not path.exists()
    pre_path = ROOT / 'results/column_language_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_EQUALITY_LANGUAGE_KERNEL_AND_RELAXATION_BOUNDARY_PREFLIGHT'
    for name, h in pre['hashes'].items():
        assert inp.sha(ROOT / name) == h
    assert libraries() == pre['libraries']
    integrity()
    with np.load(ROOT / 'results/column_language_model.npz', allow_pickle=False) as model_file:
        lp, offsets = model_file['logp'].copy(), model_file['offsets'].copy()
    book = inp.source('frankenstein')
    directory = ROOT / 'results/column_language'
    worker_directory = directory / 'workers'
    worker_directory.mkdir(parents=True, exist_ok=True)
    r = {'status': 'RUNNING_SYNTHETIC_TRANSDUCTIVE_LANGUAGE_ONLY',
         'hashes': pre['hashes'] | {'results/column_language_preflight.json': inp.sha(pre_path)},
         'libraries': libraries(), 'analysis_cells_loaded': 1036,
         'target_fits': 0, 'target_patterns_built': 0, 'mechanical_key_fits': 0,
         'tests': [], 'renamings': [], 'assignment_calls': 0}
    def save():
        path.write_text(json.dumps(r, indent=2) + '\n')
    save()
    for dataset in range(8):
        fixture = inp.generate(dataset % 4, lp, offsets, book, dataset >= 4)
        assert fixture == c.fixture(dataset % 4, lp, offsets, book.tolist(), dataset >= 4)
        groups, lengths = inp.classes(fixture['raw'])
        assert np.array_equal(groups, inp.classes(fixture['plain'])[0])
        input_path = worker_directory / f'input_{dataset}.npz'
        fit_path = worker_directory / f'fit_{dataset}.json.gz'
        fixture_path = directory / f'fixture_{dataset}.json.gz'
        assert not input_path.exists() and not fit_path.exists() and not fixture_path.exists()
        np.savez_compressed(input_path, groups=groups, lengths=lengths, logp=lp, offsets=offsets, alphabet=np.array(26),
                            start_seeds=np.array([inp.seed('start', dataset, j) for j in range(8)]),
                            fit_seeds=np.array([inp.seed('fit', dataset, j) for j in range(8)]))
        fixture_path.write_bytes(gzip.compress(json.dumps(fixture, separators=(',', ':')).encode(), mtime=0))
        start = time.monotonic()
        process = subprocess.run([sys.executable, '-B', str(HERE / 'worker.py'), str(input_path), str(fit_path)], cwd=ROOT, check=False)
        assert process.returncode == 0, 'Worker failure preserved; no replacement or partial recovery claim'
        fit = json.loads(gzip.decompress(fit_path.read_bytes()))
        with np.load(input_path, allow_pickle=False) as f:
            data = {name: f[name].copy() for name in f.files}
        c.validate_fit(fit, data)
        measured = c.diagnostic(fixture, fit, lp, offsets)
        entry = {'dataset': dataset, 'kind': fixture['kind'], 'index': fixture['index'],
                 'worker_input': input_path.relative_to(ROOT).as_posix(), 'worker_input_sha256': inp.sha(input_path),
                 'fit': fit_path.relative_to(ROOT).as_posix(), 'fit_sha256': inp.sha(fit_path),
                 'fixture': fixture_path.relative_to(ROOT).as_posix(), 'fixture_sha256': inp.sha(fixture_path),
                 'diagnostic': measured, 'assignment_calls': fit['assignment_calls'],
                 'worker_plus_retained_check_seconds': time.monotonic() - start}
        r['tests'].append(entry)
        r['assignment_calls'] += fit['assignment_calls']
        save()
        print('Column language', dataset, fixture['source_type'], measured['full_correct'], '/1036', measured['gate'], flush=True)
    base = inp.generate(0, lp, offsets, book)
    for i in range(16):
        rng = random.Random(inp.seed('rename', i))
        raw = {name: row[:] for name, row in base['raw'].items()}
        for t in range(137):
            p = rng.sample(range(83), 83)
            for row in raw.values():
                if t < len(row):
                    row[t] = p[row[t]]
        assert np.array_equal(inp.classes(raw)[0], inp.classes(base['raw'])[0])
        r['renamings'].append({'index': i, 'raw_sha256': inp.digest(raw)})
    assert r['assignment_calls'] == 876800
    r['recovery_gate'] = 'PASS_TRANSDUCTIVE_TEXT_ONLY' if all(x['diagnostic']['gate'] for x in r['tests'][:4]) else 'FAILED_RECOVERY_GATE'
    r['status'] = 'FINISHED_COLUMN_LANGUAGE_CALIBRATION_AUDIT_PENDING'
    save()
    print('N68 result', r['recovery_gate'], inp.sha(path), flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
