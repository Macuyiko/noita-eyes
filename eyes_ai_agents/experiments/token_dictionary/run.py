"""N58 prefix-only workers, frozen calibration, then conditionally target/nulls."""
import json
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
from experiments.token_dictionary import engine as e

HERE = Path(__file__).resolve().parent
WORK = ROOT / 'results/token_dictionary_work'


def worker(inp, out):
    data = json.loads(Path(inp).read_text())
    assert set(data) == {'index', 'prefixes'} and sum(map(len, data['prefixes'])) == 688
    m = e.model()
    warm = e.layout([[0, 1, 2], [3, 4, 3]])
    e.search(*warm, m['tokens'], m['lengths'], m['logmass'], m['lognorm'], 123, 1)
    print('READY', flush=True)
    arrays = e.layout(data['prefixes'])
    result = {'index': data['index'], 'status': 'RUNNING', 'model_sha256': m['sha256'], 'restarts': []}
    start = time.monotonic()
    for j in range(8):
        number = e.seed(f'fit-{data["index"]}', j)
        best, bk, current, ck, accepted, trace = e.search(*arrays, m['tokens'], m['lengths'], m['logmass'], m['lognorm'], number, 250000)
        result['restarts'].append({'seed': number, 'proposals': 250000, 'best_score': best,
                                   'best_key': bk.tolist(), 'best_key_sha256': e.digest(bk.tolist()),
                                   'current_score': current, 'current_key': ck.tolist(),
                                   'current_key_sha256': e.digest(ck.tolist()), 'accepted': accepted, 'trace': trace.tolist()})
        Path(out).write_text(json.dumps(result, indent=2) + '\n')
    result['elapsed_seconds'] = time.monotonic() - start
    result['status'] = 'FINISHED'
    Path(out).write_text(json.dumps(result, indent=2) + '\n')
    print('DONE', result['elapsed_seconds'], flush=True)


def evaluate(raw, key, m, truth=None):
    arrays = e.layout(raw)
    full = float(np.sum(e.all_scores(arrays[0], arrays[1], np.array(key), m['tokens'], m['lengths'], m['logmass'], m['lognorm'], 26)))
    prefix = e.layout([row[:2 * len(row) // 3] for row in raw])
    train = float(np.sum(e.all_scores(prefix[0], prefix[1], np.array(key), m['tokens'], m['lengths'], m['logmass'], m['lognorm'], 26)))
    text, bounds = [], []
    for row in raw:
        words = [m['strings'][key[c]] for c in row]
        text.append(''.join(words))
        bounds.append(np.concatenate(([0], np.cumsum([len(w) for w in words]))).tolist())
    result = {'training_loglikelihood': train, 'full_loglikelihood': full,
              'conditional_suffix_loglikelihood': full - train, 'plaintext': text,
              'plaintext_character_lengths': list(map(len, text)), 'plaintext_character_boundaries': bounds}
    if truth is not None:
        a = sum(key[c] == t for row, target in zip(raw, truth) for c, t in zip(row[:2 * len(row) // 3], target))
        b = sum(key[c] == t for row, target in zip(raw, truth) for c, t in zip(row[2 * len(row) // 3:], target[2 * len(row) // 3:]))
        result.update(training_correct_tokens=a, suffix_correct_tokens=b, training_accuracy=a / 688, suffix_accuracy=b / 348)
    return result


def fit(raw, index, m, truth=None):
    inp, out, log = (WORK / f'fit_{index}_{tail}' for tail in ('input.json', 'worker.json', 'worker.log'))
    assert not inp.exists() and not out.exists() and not log.exists()
    inp.write_text(json.dumps({'index': index, 'prefixes': [row[:2 * len(row) // 3] for row in raw]}) + '\n')
    process = subprocess.Popen([sys.executable, '-B', str(Path(__file__)), '--worker', str(inp), str(out)],
                               cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    ready = queue.Queue()
    def read_ready():
        ready.put(process.stdout.readline())
    thread = threading.Thread(target=read_ready, daemon=True)
    thread.start()
    try:
        first = ready.get(timeout=120)
    except queue.Empty:
        process.kill()
        text, _ = process.communicate()
        log.write_text(text)
        raise RuntimeError('Worker startup/JIT exceeded120s, no candidate admitted')
    if first.strip() != 'READY':
        rest, _ = process.communicate()
        log.write_text(first + rest)
        raise RuntimeError('Worker failed before search readiness')
    start = time.monotonic()
    timeout = False
    try:
        rest, _ = process.communicate(timeout=900)
    except subprocess.TimeoutExpired:
        timeout = True
        process.kill()
        rest, _ = process.communicate()
    wall = time.monotonic() - start
    log.write_text(first + rest)
    assert process.poll() is not None
    if timeout:
        result = {'status': 'UNKNOWN_TIMEOUT', 'selected': None, 'deadline_seconds': 900}
    else:
        assert process.returncode == 0, log.read_text()
        result = json.loads(out.read_text())
        assert result['status'] == 'FINISHED' and result['elapsed_seconds'] <= 900
        best = max(result['restarts'], key=lambda row: row['best_score'])
        result['selected'] = best['best_key']
        result['evaluation'] = evaluate(raw, best['best_key'], m, truth)
        if truth is not None:
            result['gate'] = result['evaluation']['training_accuracy'] >= .9 and result['evaluation']['suffix_accuracy'] >= .9
    result['parent_fit_wall_seconds'] = wall
    result['exit_code'], result['reaped'] = process.returncode, True
    result['files'] = {p.relative_to(ROOT).as_posix(): e.sha(p) for p in (inp, out, log) if p.exists()}
    print('Fit', index, result['status'], 'recovery', result.get('evaluation', {}).get('training_correct_tokens'),
          result.get('evaluation', {}).get('suffix_correct_tokens'), 'seconds', round(wall, 3), flush=True)
    return result


def main():
    path = ROOT / 'results/token_dictionary.json'
    assert not path.exists()
    pre_path = ROOT / 'results/token_dictionary_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['status'] == 'PASS_PREFLIGHT'
    for p, h in pre['hashes'].items():
        assert e.sha(ROOT / p) == h
    m = e.model()
    assert m['sha256'] == pre['model_sha256']
    corpus_path = ROOT / 'data/corpus.json'
    assert e.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    assert tuple(len(corpus[n]) for n in e.NAMES) == e.LENGTHS
    plants = e.fixtures(m)
    assert len(plants) == 4 and all(p['status'] == 'AVAILABLE' for p in plants), 'UNKNOWN_INPUT; no replacement authorized'
    r = {'schema': 'eyes-token-dictionary-v1', 'status': 'RUNNING_CALIBRATION',
         'inventory': m['strings'], 'model_sha256': m['sha256'], 'language_sha256': m['language_sha256'],
         'coordinates': 'zero-based/header-inclusive/half-open ciphertext tokens; plaintext character boundaries explicitly converted',
         'plants': plants, 'fits': [], 'target_fits': 0, 'all_gates_pass': False, 'analysis_symbols_loaded': 1036,
         'versions': {'numpy': np.__version__, 'numba': numba.__version__, 'scipy': scipy.__version__},
         'hashes': {**pre['hashes'], pre_path.relative_to(ROOT).as_posix(): e.sha(pre_path),
                    Path(__file__).relative_to(ROOT).as_posix(): e.sha(__file__)}}
    WORK.mkdir(exist_ok=True)
    def save():
        path.write_text(json.dumps(r, indent=2) + '\n')
    save()
    for i, plant in enumerate(plants):
        r['fits'].append(fit(plant['raw'], i, m, plant['token_truth']))
        save()
    r['all_gates_pass'] = all(f.get('gate', False) for f in r['fits'])
    r['status'] = 'FINISHED_CALIBRATION_AUDIT_PENDING'
    snapshot = ROOT / 'results/token_dictionary_calibration.json'
    assert not snapshot.exists()
    snapshot.write_text(json.dumps(r, indent=2) + '\n')
    save()
    check = subprocess.run([sys.executable, '-B', str(HERE / 'check.py'), '--calibration'], cwd=ROOT, capture_output=True, text=True)
    (WORK / 'calibration_audit.log').write_text(check.stdout + check.stderr)
    assert check.returncode == 0, check.stdout + check.stderr
    audit_path = ROOT / 'results/token_dictionary_calibration_audit.json'
    r['calibration_audit_sha256'] = e.sha(audit_path)
    if not r['all_gates_pass']:
        r['status'] = 'FINISHED_RECOVERY_GATE_FAILED_UNKNOWN_METHOD_AUDIT_PENDING'
        save()
        print('Calibration FAILED: no actual/control fits.', e.sha(path), flush=True)
        return
    controls = e.controls(corpus)
    assert [e.digest(c) for c in controls] == pre['controls_sha256']
    r['controls'] = controls
    r['status'] = 'RUNNING_TARGET_CONTROLS'
    plans = [[corpus[n] for n in e.NAMES]] + [[control['raw'][n] for n in e.NAMES] for control in controls]
    for i, raw in enumerate(plans, 4):
        r['fits'].append(fit(raw, i, m))
        r['target_fits'] += 1
        save()
    target = r['fits'][4]['evaluation']['conditional_suffix_loglikelihood'] if r['fits'][4]['status'] == 'FINISHED' else None
    nulls = [f['evaluation']['conditional_suffix_loglikelihood'] for f in r['fits'][5:] if f['status'] == 'FINISHED']
    r['target_beats_all_controls'] = target is not None and len(nulls) == 16 and all(target > value for value in nulls)
    r['status'] = 'FINISHED_TARGET_CONTROLS_MEANING_REVIEW_AND_AUDIT_PENDING'
    save()
    print('Finished target/control fits; control separation', r['target_beats_all_controls'], e.sha(path), flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker(sys.argv[2], sys.argv[3])
    else:
        main()
