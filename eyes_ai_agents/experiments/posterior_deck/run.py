"""Frozen N57 synthetic recovery, with prefix-only process isolation/deadlines."""
import json
import math
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

import numba
import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.posterior_deck import engine as e

HERE = Path(__file__).resolve().parent
WORK = ROOT / 'results/posterior_deck_work'


def worker(input_path, output_path):
    data = json.loads(Path(input_path).read_text())
    assert set(data) == {'raw_prefixes', 'dataset_index'}
    assert sum(map(len, data['raw_prefixes'])) == 688
    probabilities, logs, model_hash = e.model()
    warm = e.layout([[0, 1, 0], [2, 3, 2]])
    e.search(*warm, probabilities[0], probabilities[1], logs, 123, 1)
    print('READY', flush=True)
    index = data['dataset_index']
    arrays = e.layout(data['raw_prefixes'])
    result = {'dataset_index': index, 'restarts': [], 'status': 'RUNNING', 'model_sha256': model_hash}
    start = time.monotonic()
    for j in range(4):
        number = e.seed(f'fit-{index}', j)
        values = e.search(*arrays, probabilities[0], probabilities[1], logs, number, 20000)
        best, bq, bf, current, cq, cf, counts, trace, failures = values
        restart = {'seed': number, 'iterations': 20000, 'best_loglikelihood': best,
                   'best_Q': bq.tolist(), 'best_F': bf.tolist(), 'current_loglikelihood': current,
                   'current_Q': cq.tolist(), 'current_F': cf.tolist(), 'counters': counts.tolist(),
                   'trace': trace.tolist(), 'posterior_failures': failures,
                   'best_key_sha256': e.digest({'Q': bq.tolist(), 'F': bf.tolist()}),
                   'current_key_sha256': e.digest({'Q': cq.tolist(), 'F': cf.tolist()})}
        result['restarts'].append(restart)
        Path(output_path).write_text(json.dumps(result, indent=2) + '\n')
    result['elapsed_seconds'] = time.monotonic() - start
    result['status'] = 'FINISHED'
    Path(output_path).write_text(json.dumps(result, indent=2) + '\n')
    print('DONE', result['elapsed_seconds'], flush=True)


def evaluate(fixture, q, mapping, logs):
    arrays = e.layout(fixture['raw'])
    codes = e.ranks(*arrays, np.array(q))
    decoded_flat = np.array(mapping)[codes]
    decoded = [decoded_flat[start:start + length].tolist() for start, length in zip(arrays[1], arrays[2])]
    cut = [2 * n // 3 for n in e.LENGTHS]
    training_rows = [row[:c] for row, c in zip(fixture['raw'], cut)]
    prefix = e.layout(training_rows)
    training = e.likelihood(e.ranks(*prefix, np.array(q)), prefix[1], prefix[2], np.array(mapping), logs, 3)
    full = e.likelihood(codes, arrays[1], arrays[2], np.array(mapping), logs, 3)
    train_correct = sum(a == b for text, truth, c in zip(decoded, fixture['plain'], cut) for a, b in zip(text[:c], truth[:c]))
    suffix_correct = sum(a == b for text, truth, c in zip(decoded, fixture['plain'], cut) for a, b in zip(text[c:], truth[c:]))
    ranks = [codes[start:start + length].tolist() for start, length in zip(arrays[1], arrays[2])]
    return {'training_loglikelihood': training, 'full_loglikelihood': full,
            'suffix_conditional_loglikelihood': full - training,
            'training_correct': train_correct, 'suffix_correct': suffix_correct,
            'training_accuracy': train_correct / 688, 'suffix_accuracy': suffix_correct / 348,
            'decoded': decoded, 'ranks_sha256': e.digest(ranks)}


def main():
    output = ROOT / 'results/posterior_deck.json'
    assert not output.exists(), 'Preserve original outcomes'
    pre_path = ROOT / 'results/posterior_deck_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_PREFLIGHT'
    for name, expected in pre['hashes'].items():
        assert e.sha(ROOT / name) == expected
    corpus_path = ROOT / 'data/corpus.json'
    assert e.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[name]) for name in e.NAMES) == e.LENGTHS
    probabilities, logs, model_hash = e.model()
    fixtures = e.fixtures(probabilities)
    report = {'schema': 'eyes-posterior-deck-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'hashes': {p.relative_to(ROOT).as_posix(): e.sha(p) for p in (
                  HERE / 'PROTOCOL.md', HERE / 'engine.py', HERE / 'run.py', HERE / 'check.py',
                  HERE / 'test_engine.py', HERE / 'PREFLIGHT_FAILURES.md', pre_path, corpus_path,
                  ROOT / 'experiments/collapsed_rank/engine.py',
                  ROOT / 'experiments/homophonic_language/resources/en.txt',
                  ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt')},
              'versions': {'numpy': np.__version__, 'numba': numba.__version__, 'scipy': scipy.__version__},
              'model_sha256': model_hash, 'fixtures': fixtures, 'datasets': [], 'analysis_corpus_cells': 1036,
              'target_fits': 0, 'target_likelihood_calls': 0, 'status': 'RUNNING'}
    WORK.mkdir(exist_ok=True)
    def save():
        output.write_text(json.dumps(report, indent=2) + '\n')
    save()
    for i, fixture in enumerate(fixtures):
        inp, out, log = (WORK / f'dataset_{i}_{name}' for name in ('input.json', 'worker.json', 'worker.log'))
        assert not inp.exists() and not out.exists() and not log.exists()
        prefixes = [row[:2 * len(row) // 3] for row in fixture['raw']]
        inp.write_text(json.dumps({'raw_prefixes': prefixes, 'dataset_index': i}) + '\n')
        command = [sys.executable, '-B', str(Path(__file__)), '--worker', str(inp), str(out)]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=ROOT)
        # Bound startup separately; compile/model loading excluded from the 600s fit deadline.
        lines = queue.Queue()
        def first_line():
            lines.put(process.stdout.readline())
        reader = threading.Thread(target=first_line, daemon=True)
        reader.start()
        try:
            first = lines.get(timeout=120)
        except queue.Empty:
            process.kill()
            tail, _ = process.communicate()
            log.write_text(tail)
            raise RuntimeError('Worker compilation/startup exceeded 120s, no fit admitted')
        if first.strip() != 'READY':
            tail, _ = process.communicate()
            log.write_text(first + tail)
            raise RuntimeError('Worker failed before fit readiness')
        start = time.monotonic()
        timeout = False
        try:
            tail, _ = process.communicate(timeout=600)
        except subprocess.TimeoutExpired:
            timeout = True
            process.kill()
            tail, _ = process.communicate()
        wall = time.monotonic() - start
        log.write_text(first + tail)
        assert process.poll() is not None
        if timeout:
            dataset = {'dataset_index': i, 'status': 'UNKNOWN_TIMEOUT', 'selected': None,
                       'requested_seconds': 600, 'parent_fit_wall_seconds': wall,
                       'exit_code': process.returncode, 'reaped': True}
        else:
            assert process.returncode == 0, log.read_text()
            dataset = json.loads(out.read_text())
            assert dataset['status'] == 'FINISHED' and dataset['elapsed_seconds'] <= 600
            best = max(dataset['restarts'], key=lambda r: r['best_loglikelihood'])
            dataset['selected'] = {'Q': best['best_Q'], 'F': best['best_F'], 'key_sha256': best['best_key_sha256']}
            dataset['evaluation'] = evaluate(fixture, best['best_Q'], best['best_F'], logs)
            ev = dataset['evaluation']
            dataset['recovery_gate'] = ev['training_accuracy'] >= .9 and ev['suffix_accuracy'] >= .9
            positions = {c: k for k, c in enumerate(fixture['initial'])}
            relative = [positions[c] for c in best['best_Q']]
            dataset['Q_kendall_distance'] = sum(relative[j] > relative[k] for j in range(83) for k in range(j + 1, 83))
            dataset['F_matches_nonzero'] = sum(a == b for a, b in zip(best['best_F'][1:], fixture['F'][1:]))
            dataset['parent_fit_wall_seconds'] = wall
            dataset['exit_code'], dataset['reaped'] = process.returncode, True
        dataset['files'] = {p.relative_to(ROOT).as_posix(): e.sha(p) for p in (inp, out, log) if p.exists()}
        report['datasets'].append(dataset)
        save()
        print('Finished', fixture['kind'], i, dataset['status'],
              (dataset.get('evaluation', {}).get('training_correct'), dataset.get('evaluation', {}).get('suffix_correct')),
              'wall', round(wall, 3), flush=True)
    report['all_positive_gates_pass'] = all(d.get('recovery_gate', False) for d in report['datasets'][:4])
    report['status'] = ('FINISHED_RECOVERY_GATE_PASS_AUDIT_PENDING' if report['all_positive_gates_pass']
                        else 'FINISHED_RECOVERY_GATE_FAILED_UNKNOWN_METHOD_AUDIT_PENDING')
    save()
    print('N57 result', e.sha(output), 'positive gates', report['all_positive_gates_pass'])


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker(sys.argv[2], sys.argv[3])
    else:
        main()
