"""N70 preflight and isolated blind synthetic recovery orchestration."""
import gzip
import json
import random
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
import scipy
import numba
import llvmlite
from numba import _helperlib
from scipy.optimize import linear_sum_assignment, _lsap

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.joint_clock_blocks import inputs as inp, engine as e, check as c


def integrity():
    assert inp.sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert [len(raw[name]) for name in inp.NAMES] == list(inp.LENGTHS)


def bindings():
    files = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'check.py', 'worker.py', 'run.py')]
    files += [ROOT / name for name in ('data/corpus.json', 'results/column_language.json', 'results/column_language_audit.json',
                                      'results/column_language_model.npz', 'experiments/reserve_plaintext/resources/frankenstein.txt')]
    return {p.relative_to(ROOT).as_posix(): inp.sha(p) for p in files}


def libraries():
    return {'numpy': np.__version__, 'scipy': scipy.__version__, 'numba': numba.__version__, 'llvmlite': llvmlite.__version__,
            'python': sys.version, 'files': [{'module': m.__name__, 'path': str(Path(m.__file__).resolve()), 'sha256': inp.sha(m.__file__)}
                                           for m in (np, scipy, numba, llvmlite, _helperlib, _lsap)]}


def tiny_data(i, short=False):
    training, raw, lengths = inp.tiny(i)
    other_training, other_raw, other_lengths = c.tiny(i)
    assert training == other_training and np.array_equal(raw, other_raw) and np.array_equal(lengths, other_lengths)
    lp, offsets = inp.small_model(training, 3)
    scalar_lp, scalar_offsets = c.small_model(training, 3)
    assert np.max(abs(lp - scalar_lp)) < 1e-12 and np.array_equal(offsets, scalar_offsets)
    starts = [inp.seed('short_start', i, r) for r in range(2)] if short else [inp.seed('tiny_start', i)]
    fits = [inp.seed('short_fit', i, r) for r in range(2)] if short else [1]
    return {'raw': raw, 'lengths': lengths, 'logp': lp, 'offsets': offsets, 'n': 7, 'alphabet': 3, 'cap': 4,
            'start_seeds': np.array(starts), 'fit_seeds': np.array(fits), 'sweeps': 3}


def preflight():
    path = ROOT / 'results/joint_clock_blocks_preflight.json'
    assert not path.exists()
    integrity()
    inp.model()
    assert inp.book() == c.book()
    result = {'status': 'RUNNING_PREFLIGHT', 'fixtures': [], 'short_replays': [], 'negative_fixtures': c.negatives(), 'hashes': bindings()}
    for i in range(128):
        d = tiny_data(i)
        raw, lengths, lp, offsets = (d[k] for k in ('raw', 'lengths', 'logp', 'offsets'))
        g = e.classes(raw, lengths)
        assert np.array_equal(g, c.groups(raw, lengths))
        x, q, s, K = e.initial(raw, g, lengths, 7, 3, 4, d['start_seeds'][0])
        literal = c.initial(raw, lengths, 7, 3, 4, d['start_seeds'][0])
        assert all(np.array_equal(a, b) for a, b in zip((x, q, s, K), literal))
        t = i % raw.shape[1]
        ids = e.indices(x, lengths, 3)
        assert np.array_equal(ids, c.literal_indices(x, lengths, 3))
        actual = [e.q_cost(raw, x, lengths, s, K, 7), e.s_cost(raw, x, lengths, q, K, 7, 3, 4),
                  e.phase_cost(raw, x, lengths, q, s, t, 7), e.letter_cost(raw, g, lengths, q, s, K, t, 7, 3)]
        expected = c.costs(raw, x, lengths, q, s, K, 7, 3, 4, t)
        assert all(np.array_equal(a, b) for a, b in zip(actual, expected))
        w = e.lm_weights(x, ids, g, lengths, t, lp, offsets, 3)
        assert np.max(abs(w - c.lm_weights(x, g, lengths, t, lp, offsets, 3))) < 1e-9
        record = {'index': i, 'raw': raw.tolist(), 'lengths': lengths.tolist(), 'q_cost': actual[0].tolist(), 's_cost': actual[1].tolist(),
                  'phase_cost': actual[2].tolist(), 'letter_cost': actual[3].tolist(), 'LM_weights': w.tolist(), 'optima': {}}
        if i < 32:
            rng = np.random.RandomState(inp.seed('optima', i))
            for name, cost in zip(('q', 's', 'letter', 'phase'), (actual[0], actual[1], actual[3], actual[2])):
                objective = -cost + rng.random_sample(cost.shape)
                if name == 'phase':
                    assignment = int(np.argmax(objective))
                    value = float(objective[assignment])
                else:
                    assignment = linear_sum_assignment(-objective)[1].tolist()
                    value = float(sum(objective[row, col] for row, col in enumerate(assignment)))
                record['optima'][name] = {'assignment': assignment, 'objective': value}
        letters = np.array(random.Random(inp.seed('replacement', i)).sample(range(3), w.shape[0]))
        e.apply(x, ids, g, lengths, t, letters, 3)
        assert np.array_equal(ids, c.literal_indices(x, lengths, 3))
        snap = e.snapshot(raw, x, lengths, q, s, K, 7, lp, offsets, 3)
        c.state_guard(snap, d)
        result['fixtures'].append(record)
    for i in range(16):
        d = tiny_data(i, short=True)
        fit = e.fit(d['raw'], d['lengths'], d['logp'], d['offsets'], 7, 3, 4, d['start_seeds'], d['fit_seeds'], 3)
        c.validate_fit(fit, d, replay=True)
        result['short_replays'].append({'index': i, 'fit': fit})
    c.audit_preflight(result)
    result['status'] = 'PASS_SCALAR_COSTS_EXHAUSTIVE_BLOCK_OPTIMA_SHORT_REPLAY_AND_NEGATIVES'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N70 preflight', inp.sha(path), flush=True)


def main():
    path = ROOT / 'results/joint_clock_blocks.json'
    assert not path.exists()
    pre_path = ROOT / 'results/joint_clock_blocks_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'].startswith('PASS_')
    assert pre['hashes'] == bindings()
    integrity()
    lp, offsets = inp.model()
    source = inp.book()
    directory = ROOT / 'results/joint_clock_blocks'
    directory.mkdir(exist_ok=True)
    result = {'status': 'RUNNING_BLIND_JOINT_CALIBRATION', 'hashes': bindings() | {pre_path.relative_to(ROOT).as_posix(): inp.sha(pre_path)},
              'libraries': libraries(), 'tests': [], 'renamings': [], 'analysis_cells_loaded': 1036, 'actual_target_fits': 0, 'HTTP_requests': 0}
    def save():
        path.write_text(json.dumps(result, indent=2) + '\n')
    save()
    fixtures = []
    for index in range(8):
        start = time.monotonic()
        fixture = inp.generate(index % 4, lp, offsets, source, index >= 4)
        assert fixture == c.generate(index % 4, lp, offsets, source, index >= 4)
        fixtures.append(fixture)
        raw = np.full((9, 137), -1, dtype=np.int64)
        for r, name in enumerate(inp.NAMES):
            raw[r, :inp.LENGTHS[r]] = fixture['raw'][name]
        data = {'raw': raw, 'lengths': np.array(inp.LENGTHS), 'logp': lp, 'offsets': offsets, 'n': 83, 'alphabet': 26, 'cap': 30,
                'start_seeds': np.array([inp.seed('start', index, j) for j in range(8)]),
                'fit_seeds': np.array([inp.seed('fit', index, j) for j in range(8)]), 'sweeps': 120}
        c.input_guard(data)
        truth_path, input_path, fit_path = (directory / f'{index}_{suffix}' for suffix in ('truth.json.gz', 'input.npz', 'fit.json.gz'))
        assert not any(p.exists() for p in (truth_path, input_path, fit_path))
        truth_path.write_bytes(gzip.compress(json.dumps(fixture, separators=(',', ':')).encode(), mtime=0))
        np.savez_compressed(input_path, **data)
        process = subprocess.run([sys.executable, '-B', str(HERE / 'worker.py'), str(input_path), str(fit_path)], capture_output=True, text=True)
        if process.returncode:
            result['worker_failure'] = {'index': index, 'returncode': process.returncode, 'stdout': process.stdout, 'stderr': process.stderr}
            result['status'] = 'FAILED_WORKER_PRESERVED'
            save()
            raise RuntimeError(process.stdout + process.stderr)
        print(process.stdout.strip(), flush=True)
        fit = json.loads(gzip.decompress(fit_path.read_bytes()))
        assert fit['worker_input_sha256'] == inp.sha(input_path)
        c.validate_fit(fit, data)
        chosen = fit['restarts'][fit['selected_restart']]['best']
        accuracy = c.accuracy(fixture, chosen)
        truth = np.full(raw.shape, -1, dtype=np.int64)
        for r, name in enumerate(inp.NAMES):
            truth[r, :inp.LENGTHS[r]] = fixture['plain'][name]
        truth_LM = c.lm_score(truth, data['lengths'], lp, offsets, 26)
        result['tests'].append({'index': index, 'kind': fixture['kind'], 'accuracy': accuracy,
                                'given_truth_LM_after_selection': truth_LM,
                                'fixture': truth_path.relative_to(ROOT).as_posix(), 'fixture_sha256': inp.sha(truth_path),
                                'worker_input': input_path.relative_to(ROOT).as_posix(), 'worker_input_sha256': inp.sha(input_path),
                                'fit': fit_path.relative_to(ROOT).as_posix(), 'fit_sha256': inp.sha(fit_path),
                                'worker_plus_checks_seconds': time.monotonic() - start})
        save()
        print('N70 dataset', index, accuracy['full_correct'], 'mechanical errors', chosen['mismatches'], 'gate', accuracy['gate'], flush=True)
    first = fixtures[0]
    for i in range(16):
        permutation = random.Random(inp.seed('rename', i)).sample(range(83), 83)
        q = [0] * 83
        for c0 in range(83):
            q[permutation[c0]] = first['q'][c0]
        raw = {name: [permutation[c0] for c0 in row] for name, row in first['raw'].items()}
        assert all((q[cipher] + first['K'][t]) % 83 == first['s'][first['plain'][name][t]] for name, row in raw.items() for t, cipher in enumerate(row))
        result['renamings'].append({'index': i, 'permutation': permutation, 'raw_sha256': inp.digest(raw), 'q_sha256': inp.digest(q)})
    result['all_positive_gates_pass'] = all(entry['accuracy']['gate'] for entry in result['tests'][:4])
    result['status'] = 'FINISHED_BLIND_JOINT_CALIBRATION_AUDIT_PENDING'
    save()
    print('N70 result', inp.sha(path), flush=True)


if __name__ == '__main__':
    preflight() if '--preflight' in sys.argv else main()
