"""N75 strict independent recovery admission before target/control inputs."""
import gzip
import itertools
import json
import random
import subprocess
import sys
import time
import traceback
from pathlib import Path
import numpy as np
import numba
import llvmlite
from numba import _helperlib
from numpy._core import _multiarray_umath

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.tag_clock import inputs as inp, engine as e, check as c


def bindings():
    paths = [HERE / name for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'check.py', 'worker.py', 'run.py')]
    paths += [ROOT / name for name in ('data/corpus.json', 'results/conditional_gap.json', 'results/joint_reserve_language.json',
                                      'experiments/homophonic_language/resources/en.txt', 'experiments/reserve_plaintext/resources/frankenstein.txt')]
    model = ROOT / 'results/tag_clock_model.npz'
    if model.exists():
        paths.append(model)
    for name in ('results/tag_clock_preflight_failure.json', 'results/tag_clock_short_replay_diagnostic.json',
                 'experiments/tag_clock/preflight_resolution.json', 'experiments/tag_clock/diagnose_short.py'):
        path = ROOT / name
        if path.exists():
            paths.append(path)
    original = HERE / 'preflight_original'
    if original.exists():
        paths += [original / name for name in ('PROTOCOL.md', 'engine.py', 'inputs.py', 'check.py', 'worker.py', 'run.py')]
    return {p.relative_to(ROOT).as_posix(): inp.sha(p) for p in paths}


def libraries():
    return {'numpy': np.__version__, 'numba': numba.__version__, 'llvmlite': llvmlite.__version__, 'python': sys.version,
            'files': [{'module': m.__name__, 'path': str(Path(m.__file__).resolve()), 'sha256': inp.sha(m.__file__)}
                      for m in (np, numba, llvmlite, _helperlib, _multiarray_umath)]}


def grid_data(rows, quad, unigrams, starts, fits, proposals):
    lengths = np.array(list(map(len, rows)), dtype=np.int64)
    grid = np.full((len(rows), int(max(lengths))), -1, dtype=np.int64)
    for i, row in enumerate(rows):
        grid[i, :len(row)] = row
    return {'prefix_codes': grid, 'prefix_lengths': lengths, 'quad': quad, 'unigrams': unigrams,
            'start_seeds': np.array(starts, dtype=np.int64), 'fit_seeds': np.array(fits, dtype=np.int64), 'proposals': proposals}


def preflight():
    path, model_path = ROOT / 'results/tag_clock_preflight.json', ROOT / 'results/tag_clock_model.npz'
    assert not path.exists() and not model_path.exists()
    inp.corpus()  # Full integrity/shape only, not target tag transformation.
    holmes, info_h = inp.source('holmes')
    book, info_b = inp.source('frankenstein')
    scalar_h, scalar_h_info = c.source('holmes')
    scalar_b, scalar_b_info = c.source('frankenstein')
    assert holmes.tolist() == scalar_h and book.tolist() == scalar_b and info_h == scalar_h_info and info_b == scalar_b_info
    training = holmes[:len(holmes) * 7 // 10]
    quad, unigrams, probabilities = inp.model(training, 25)
    literal_quad, literal_unigrams, literal_tables = c.model(training.tolist(), 25)
    assert np.max(abs(quad - literal_quad)) < 2e-14 and np.max(abs(unigrams - literal_unigrams)) < 2e-14
    assert all(np.max(abs(a - b)) < 2e-14 for a, b in zip(probabilities, literal_tables))
    assert all(np.max(abs(p.reshape((-1, 25)).sum(axis=1) - 1)) < 1e-12 for p in probabilities)
    result = {'status': 'RUNNING_PREFLIGHT', 'sources': {'holmes': info_h, 'frankenstein': info_b},
              'mechanics': [], 'score_fixtures': [], 'short_replays': [], 'negative_fixtures': c.negatives(),
              'model_weights': len(quad), 'model_rows': 25 ** 3, 'training_letters': len(training)}
    resolution_path = HERE / 'preflight_resolution.json'
    if resolution_path.exists():
        result['preflight_resolution'] = json.loads(resolution_path.read_text())
    for i in range(128):
        rng = random.Random(inp.seed('mechanics', i))
        key = rng.sample(range(25), 25)
        plain = {'A': [rng.randrange(25) for _ in range(100)]}
        raw = inp.encode(plain, key, rng)
        record = {'index': i, 'key': key, 'plain': plain, 'raw': raw}
        assert record == c.mechanics_fixture(i)
        assert inp.transform(raw) == c.transform(raw) and c.mechanics_guard(raw, plain, key) == 100
        result['mechanics'].append(record)
        rng = random.Random(inp.seed('score', i))
        small_training = [rng.randrange(5) for _ in range(300)]
        rows = [[rng.randrange(5) for _ in range(length)] for length in (12, 13, 14)]
        key = rng.sample(range(5), 5)
        first, second = rng.randrange(5), rng.randrange(4)
        second += second >= first
        assert (small_training, rows, key, first, second) == c.score_fixture(i)
        small_quad, small_p, _ = inp.model(np.array(small_training), 5)
        d = grid_data(rows, small_quad, small_p, [1], [2], 200)
        grams, counts, affected, sizes = e.layout(d['prefix_codes'], d['prefix_lengths'], 5)
        mono = e.monogram_table(sum(map(len, rows)), small_p)
        key_array = np.array(key, dtype=np.int64)
        before = float(e.score(key_array, grams, counts, small_quad, mono, 5))
        cached = np.array([e.gram_score(key_array, gram, small_quad, 5) for gram in grams])
        marks, touched, proposed = np.zeros(len(grams), dtype=np.int64), np.empty(len(grams), dtype=np.int64), np.empty(len(grams))
        delta, length = e.swap_delta(key_array, first, second, counts, grams, affected, sizes, small_quad, mono,
                                     cached, marks, 1, touched, proposed)
        after = float(e.score(key_array, grams, counts, small_quad, mono, 5))
        assert abs(before - c.score_key(rows, key, small_quad, small_p)) < 1e-9
        assert abs(after - before - delta) < 1e-9
        committed = cached.copy()
        for j in range(length):
            committed[touched[j]] = proposed[j]
        c.cache_guard(key_array.tolist(), grams.tolist(), small_quad, committed, 5)
        key_array[first], key_array[second] = key_array[second], key_array[first]
        c.cache_guard(key_array.tolist(), grams.tolist(), small_quad, cached, 5)
        values = [float(e.score(np.array(permutation), grams, counts, small_quad, mono, 5))
                  for permutation in itertools.permutations(range(5))] if i < 32 else []
        record = {'index': i, 'key': key, 'swap': [first, second], 'before': before, 'after': after,
                  'delta': float(delta), 'complete_key_scores': values}
        result['score_fixtures'].append(record)
    for i in range(16):
        small_training, rows, _, _, _ = c.score_fixture(i)
        small_quad, small_p, _ = inp.model(np.array(small_training), 5)
        d = grid_data(rows, small_quad, small_p, [inp.seed('short_start', i, r) for r in range(2)],
                      [inp.seed('short_fit', i, r) for r in range(2)], 200)
        fit = e.fit(d['prefix_codes'], d['prefix_lengths'], small_quad, small_p, d['start_seeds'], d['fit_seeds'], 200)
        c.validate_fit(fit, d, replay=True)
        result['short_replays'].append(fit)
    c.audit_preflight(result)
    np.savez_compressed(model_path, quad=quad, unigrams=unigrams)
    result['hashes'] = bindings()
    result['status'] = 'PASS_TAG_MECHANICS_MODEL_CACHE_AND_SHORT_FULL_REPLAY_PREFLIGHT'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS N75 preflight', inp.sha(path), flush=True)


def main():
    path = ROOT / 'results/tag_clock.json'
    assert not path.exists()
    pre_path = ROOT / 'results/tag_clock_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_TAG_MECHANICS_MODEL_CACHE_AND_SHORT_FULL_REPLAY_PREFLIGHT' and pre['hashes'] == bindings()
    corpus = inp.corpus()
    holmes, _ = inp.source('holmes')
    book, _ = inp.source('frankenstein')
    with np.load(ROOT / 'results/tag_clock_model.npz', allow_pickle=False) as d:
        quad, unigrams = d['quad'], d['unigrams']
    directory = ROOT / 'results/tag_clock'
    directory.mkdir(exist_ok=True)
    result = {'status': 'RUNNING_FROZEN_TAG_CLOCK_CALIBRATION', 'hashes': bindings() | {pre_path.relative_to(ROOT).as_posix(): inp.sha(pre_path)},
              'libraries': libraries(), 'analysis_cells_loaded': 1036, 'tests': [], 'actual_fits': 0, 'control_fits': 0,
              'total_proposals': 0, 'all_positive_gates_pass': None, 'specificity': None, 'HTTP_requests': 0}
    def save():
        path.write_text(json.dumps(result, indent=2) + '\n')
    def fit_case(fixture, kind):
        start = time.monotonic()
        index = fixture['index']
        codes, states = inp.transform(fixture['raw'])
        assert (codes, states) == c.transform(fixture['raw'])
        prefix = [row[:2 * len(row) // 3] for row in codes.values()]
        d = grid_data(prefix, quad, unigrams, [inp.seed('start', index, r) for r in range(8)],
                      [inp.seed('fit', index, r) for r in range(8)], 250000)
        c.input_guard(d)
        source_path, worker_path, fit_path = (directory / f'{index}_{suffix}' for suffix in ('truth_or_raw.json.gz', 'prefix_input.npz', 'fit.json.gz'))
        assert not any(p.exists() for p in (source_path, worker_path, fit_path))
        source_path.write_bytes(gzip.compress(json.dumps(fixture, separators=(',', ':')).encode(), mtime=0))
        np.savez_compressed(worker_path, **d)
        process = subprocess.run([sys.executable, '-B', str(HERE / 'worker.py'), str(worker_path), str(fit_path)], capture_output=True, text=True)
        if process.returncode:
            result['status'] = 'FAILED_WORKER_PRESERVED_NOT_CIPHER_EXCLUSION'
            result['worker_failure'] = {'index': index, 'returncode': process.returncode, 'stdout': process.stdout, 'stderr': process.stderr}
            save()
            raise RuntimeError(process.stdout + process.stderr)
        print(process.stdout.strip(), flush=True)
        fit = json.loads(gzip.decompress(fit_path.read_bytes()))
        assert fit['worker_input_sha256'] == inp.sha(worker_path)
        c.validate_fit(fit, d)
        evaluation = c.evaluate(fixture['raw'], fit, quad, unigrams, fixture.get('plain'))
        result['tests'].append({'index': index, 'kind': kind, 'fixture': source_path.relative_to(ROOT).as_posix(),
                                'fixture_sha256': inp.sha(source_path), 'worker_input': worker_path.relative_to(ROOT).as_posix(),
                                'worker_input_sha256': inp.sha(worker_path), 'fit': fit_path.relative_to(ROOT).as_posix(), 'fit_sha256': inp.sha(fit_path),
                                'evaluation': evaluation, 'worker_plus_checks_seconds': time.monotonic() - start})
        result['total_proposals'] += fit['proposals']
        save()
        print('N75 dataset', index, evaluation['accuracy'] or evaluation['suffix_score'], flush=True)
    save()
    for i in range(4):
        fixture = inp.positive(i, holmes, book)
        scalar_h, _ = c.source('holmes')
        scalar_b, _ = c.source('frankenstein')
        assert fixture == c.positive(i, scalar_h, scalar_b)
        fit_case(fixture, 'positive')
    gates_pass = all(entry['evaluation']['accuracy']['gate'] for entry in result['tests'])
    result['all_positive_gates_pass'] = gates_pass
    calibration_path = ROOT / 'results/tag_clock_calibration.json'
    assert not calibration_path.exists()
    calibration = {'status': 'FROZEN_FOUR_PLANT_CALIBRATION_PENDING_INDEPENDENT_ADMISSION', 'hashes': result['hashes'],
                   'tests': result['tests'][:], 'all_positive_gates_pass': gates_pass}
    calibration_path.write_text(json.dumps(calibration, indent=2) + '\n')
    process = subprocess.run([sys.executable, '-B', str(HERE / 'check.py'), '--calibration'], capture_output=True, text=True)
    if process.returncode:
        result['status'] = 'FAILED_INDEPENDENT_ADMISSION_AUDIT_PRESERVED'
        result['admission_failure'] = {'returncode': process.returncode, 'stdout': process.stdout, 'stderr': process.stderr}
        save()
        raise RuntimeError(process.stdout + process.stderr)
    print(process.stdout.strip(), flush=True)
    audit_path = ROOT / 'results/tag_clock_calibration_audit.json'
    admission = json.loads(audit_path.read_text())
    assert admission['calibration_sha256'] == inp.sha(calibration_path) and admission['all_positive_gates_pass'] == gates_pass
    result['hashes'] |= {calibration_path.relative_to(ROOT).as_posix(): inp.sha(calibration_path), audit_path.relative_to(ROOT).as_posix(): inp.sha(audit_path)}
    if not gates_pass:
        result['status'] = 'STOPPED_RECOVERY_GATE_FAILED_NO_TARGET_FITS'
        save()
        print('N75 recovery gate failed; no target/control fits', inp.sha(path), flush=True)
        return
    result['status'] = 'RUNNING_ADMITTED_TARGET_AND_CONTROLS'
    save()
    fit_case({'index': 4, 'kind': 'actual', 'raw': corpus}, 'actual')
    result['actual_fits'] = 1
    controls = inp.controls(corpus)
    assert controls == c.controls(corpus)
    for i, raw in enumerate(controls):
        fit_case({'index': i + 5, 'kind': 'raw-control', 'control_index': i, 'raw': raw}, 'raw-control')
        result['control_fits'] += 1
    fitted = [json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes())) for entry in result['tests'][4:]]
    available = all(len(fit['seen_slots']) == 25 for fit in fitted)
    result['specificity'] = {'available_all25_prefix_slots_on_all17': available}
    if available:
        actual = result['tests'][4]['evaluation']
        actual_value = actual['suffix_score']['total']
        result['specificity'] |= {'actual_suffix_beats_controls_count': sum(actual_value > entry['evaluation']['suffix_score']['total'] for entry in result['tests'][5:]),
                                  'actual_suffix_beats_constant': actual_value > max(actual['constant_suffix_scores'])}
    result['status'] = 'FINISHED_TAG_CLOCK_TARGET_AND_CONTROLS_AUDIT_PENDING'
    save()
    print('N75 finished', inp.sha(path), result['specificity'], flush=True)


if __name__ == '__main__':
    try:
        preflight() if '--preflight' in sys.argv else main()
    except Exception:
        if '--preflight' in sys.argv:
            failure = ROOT / 'results/tag_clock_preflight_failure.json'
            sequence = 1
            while failure.exists():
                sequence += 1
                failure = ROOT / f'results/tag_clock_preflight_failure_{sequence}.json'
            failure.write_text(json.dumps({'status': 'PRESERVED_PREFLIGHT_EXCEPTION_NOT_CIPHER_EXCLUSION', 'traceback': traceback.format_exc(),
                                           'hashes_at_failure': bindings()}, indent=2) + '\n')
        raise
