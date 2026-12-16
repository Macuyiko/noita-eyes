"""Independent N53 full-scan audit: reverse pivots, label-grouped equations.

Imports only the independent direct-equation checker, never engine/run/test code.
"""
import hashlib
import json
import random
import time
import unicodedata
from pathlib import Path

import numpy as np
from numba import njit

import check

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def normalize(path):
    lines = Path(path).read_bytes().decode('utf-8-sig').splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith('*** START OF ') and line.rstrip().endswith('***')]
    ends = [i for i, line in enumerate(lines) if line.startswith('*** END OF ') and line.rstrip().endswith('***')]
    assert len(starts) == len(ends) == 1 and starts[0] < ends[0]
    text = unicodedata.normalize('NFC', '\n'.join(lines[starts[0] + 1:ends[0]])).lower()
    text = ''.join(c for c in text if 'a' <= c <= 'z')
    return np.frombuffer(text.encode('ascii'), dtype=np.uint8).astype(np.int64) - 97, hashlib.sha256(text.encode()).hexdigest()


def paths(raw):
    occurrences = {c: [] for c in range(83)}
    position = 0
    for panel in NAMES:
        row = raw[panel]
        for t in range(2 * len(row) // 3):
            occurrences[row[t]].append((position, position + t + 1))
        position += len(row)
    forms = np.full((83, 2), -1, dtype=np.int64)
    forms[:2] = 0
    equations = []
    # Intentionally not producer order: group raw vertices from82down to0.
    for c in reversed(range(83)):
        points = occurrences[c]
        if not points:
            continue
        if c < 2:
            for base, end in points:
                equations.append([base, end, 0, 0, c])
        else:
            base0, end0 = points[0]
            forms[c] = base0, end0
            for base, end in points[1:]:
                equations.append([base, end, base0, end0, 0])
    return np.array(equations, dtype=np.int64).reshape((-1, 5)), forms


@njit
def reduced(coeff, base, pivots, p):
    n = len(coeff)
    result = np.zeros(n + 1, dtype=np.int64)
    result[:n] = coeff % p
    for col in range(n - 1, -1, -1):
        factor = result[col]
        if pivots[col] and factor:
            result[n] = (result[n] + factor * base[col, n]) % p
            for j in range(col + 1):
                result[j] = (result[j] - factor * base[col, j]) % p
    return result


@njit
def reverse_scan(counts, equations, forms, available, inverses):
    p, n = 83, counts.shape[1]
    statuses = np.zeros(available, dtype=np.uint8)
    for offset in range(available):
        basis = np.zeros((n, n + 1), dtype=np.int64)
        pivots = np.zeros(n, dtype=np.uint8)
        failed = False
        for index in range(len(equations)):
            start, end, oldstart, oldend, rhs = equations[index]
            row = np.zeros(n + 1, dtype=np.int64)
            for j in range(n):
                row[j] = (counts[offset + end, j] - counts[offset + start, j]
                          - counts[offset + oldend, j] + counts[offset + oldstart, j]) % p
            row[n] = rhs
            inserted = False
            for col in range(n - 1, -1, -1):
                factor = row[col]
                if factor:
                    if pivots[col]:
                        for j in range(col + 1):
                            row[j] = (row[j] - factor * basis[col, j]) % p
                        row[n] = (row[n] - factor * basis[col, n]) % p
                    else:
                        basis[col] = row * inverses[factor] % p
                        pivots[col] = 1
                        inserted = True
                        break
            if not inserted and row[n]:
                failed = True
                break
        if failed:
            continue
        forms_q = np.zeros((p, n + 1), dtype=np.int64)
        forms_q[1, n] = 1
        complete = True
        for c in range(2, p):
            start, end = forms[c]
            if start < 0:
                complete = False
                continue
            forms_q[c] = reduced(counts[offset + end] - counts[offset + start], basis, pivots, p)
            complete = complete and not np.any(forms_q[c, :n])
        for a in range(p):
            if forms[a, 0] < 0:
                continue
            for b in range(a):
                if forms[b, 0] >= 0 and np.all(forms_q[a] == forms_q[b]):
                    failed = True
        s = np.zeros((n, n + 1), dtype=np.int64)
        for j in range(n):
            unit = np.zeros(n, dtype=np.int64)
            unit[j] = 1
            s[j] = reduced(unit, basis, pivots, p)
            if not np.any(s[j]):
                failed = True
            for k in range(j):
                if np.all(s[j] == s[k]):
                    failed = True
        statuses[offset] = 1 if failed else (2 if complete else 3)
    return statuses


def input_check(p, sources):
    i = p['index']
    seed = int.from_bytes(hashlib.sha256(f'N53|2026102953|plant|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff
    generator = random.Random(seed)
    q = [0, 1] + generator.sample(range(2, 83), 81)
    increments = generator.sample(range(1, 83), 26)
    source = sources['frankenstein' if i < 8 else 'holmes']
    offset = generator.randrange(len(source) - 1036 + 1)
    assert p['offset'] == offset and p['q'] == q and p['s'] == increments
    text = source[offset:offset + 1036].tolist()
    at = 0
    for panel, length in zip(NAMES, LENGTHS):
        assert p['plain'][panel] == text[at:at + length]
        assert len(p['raw'][panel]) == length
        coordinate = 0
        for j, letter in enumerate(p['plain'][panel]):
            coordinate = (coordinate + increments[letter]) % 83
            assert p['raw'][panel][j] == q.index(coordinate)
        at += length
    assert p['key_sha256'] == check.digest({'q': q, 's': increments})
    assert p['raw_sha256'] == check.digest(p['raw']) and p['plain_sha256'] == check.digest(p['plain'])


def selected_check(p, fit, source):
    offset = fit['selected_offset']
    if offset is None:
        assert fit['recovered'] is None
        assert fit['evaluation'] == {'gate_passed': False, 'status': 'NO_SURVIVOR', 'suffix_correct': None}
        return
    plaintext = source[offset:offset + 1036].tolist()
    original = check.direct_rows(p['raw'], plaintext, 83, 26)
    consistent, known, _ = check.rref(original, 107, 83)
    assert consistent
    q, increments = [0, 1] + known[:81], known[81:]
    recovered = fit['recovered']
    assert recovered['q'] == q and recovered['s'] == increments
    assert fit['frozen_selection_sha256'] == check.digest({'source_offset': offset, 'key': recovered})
    evaluation = fit['evaluation']
    reverse = {value: c for c, value in enumerate(increments) if value is not None}
    prefix_chars = {c for row in p['plain'].values() for c in row[:2 * len(row) // 3]}
    correct, unknown, total = 0, 0, 0
    for panel, row in p['raw'].items():
        decoded, previous = [], 0
        for t, current in enumerate(row):
            c = None if q[current] is None or q[previous] is None else reverse.get((q[current] - q[previous]) % 83)
            decoded.append(c)
            if t >= 2 * len(row) // 3:
                total += 1
                unknown += c is None
                correct += c == p['plain'][panel][t]
            previous = current
        assert evaluation['decoded'][panel] == decoded
    q_exact = q == p['q']
    s_exact = all(increments[c] == p['s'][c] for c in prefix_chars)
    gate = p['index'] < 8 and offset == p['offset'] and q_exact and s_exact and correct >= 0.9 * total
    assert evaluation['gate_passed'] == gate and evaluation['q_exact'] == q_exact and evaluation['prefix_s_exact'] == s_exact
    assert (evaluation['suffix_correct'], evaluation['suffix_unknown'], evaluation['suffix_total']) == (correct, unknown, total)
    assert evaluation['known_s'] == sum(v is not None for v in increments)
    assert evaluation['recovered_key_sha256'] == check.digest({'q': q, 's': increments})


def main():
    path = ROOT / 'results/source_linear.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    assert report['run_status'] == 'FINISHED_CALIBRATION_ONLY_INDEPENDENT_FULL_AUDIT_PENDING'
    assert report['schema'] == 'eyes-source-linear-v1' and len(report['calibration']) == len(report['plant_inputs']) == 12
    for relative, value in report['hashes'].items():
        assert check.sha(ROOT / relative) == value, relative
    preflight_path = ROOT / 'results/source_linear_preflight.json'
    assert check.verify_preflight(json.loads(preflight_path.read_text(encoding='utf-8'))) == report['pre_target_admission']
    sources = {}
    for name, info in report['sources'].items():
        values, digest = normalize(ROOT / info['path'])
        assert digest == info['normalized_sha256'] and len(values) == info['normalized_letters']
        assert check.sha(ROOT / info['path']) == info['sha256']
        sources[name] = values
    values = sources['frankenstein']
    counts = np.zeros((len(values) + 1, 26), dtype=np.int64)
    # Different construction from producer's copying loop: one indicator column at a time.
    for c in range(26):
        counts[1:, c] = np.cumsum(values == c)
    inverse = np.array([0] + [pow(c, -1, 83) for c in range(1, 83)], dtype=np.int64)
    candidates = len(values) - 1036 + 1
    assert candidates == report['candidate_count_per_fit'] == 331357
    results, total, gates, keys = [], 0, [], set()
    journal = ROOT / 'results/source_linear_full_audit_progress.json'
    assert not journal.exists(), 'Preserve original full audit progress'
    for i, (p, entry) in enumerate(zip(report['plant_inputs'], report['calibration'])):
        assert p['index'] == entry['index'] == i
        input_check(p, sources)
        assert p['key_sha256'] not in keys
        keys.add(p['key_sha256'])
        seen = sorted({c for row in p['raw'].values() for c in row[:2 * len(row) // 3]})
        assert entry['prefix_raw_labels'] == seen and entry['prefix_coverage'] == len(seen)
        if entry['status'] == 'UNKNOWN_COVERAGE':
            assert seen != list(range(83)) and entry['fit'] is None
            results.append({'index': i, 'status': 'UNKNOWN_COVERAGE', 'candidate_checks': 0})
            gates.append(False)
            continue
        assert entry['status'] == 'FINISHED' and seen == list(range(83))
        fit = entry['fit']
        assert fit['complete'] and fit['candidates_tested'] == candidates
        status_path = ROOT / fit['statuses_path']
        assert check.sha(status_path) == fit['statuses_sha256'] and status_path.stat().st_size == candidates
        actual = np.frombuffer(status_path.read_bytes(), dtype=np.uint8)
        equations, forms = paths(p['raw'])
        start = time.monotonic()
        independent = reverse_scan(counts, equations, forms, candidates, inverse)
        elapsed = time.monotonic() - start
        assert np.array_equal(actual, independent), i
        assert fit['status_counts'] == {str(c): int(np.count_nonzero(actual == c)) for c in range(4)}
        survivors = np.flatnonzero(actual >= 2).tolist()
        assert fit['survivors'] == survivors and fit['selected_offset'] == (survivors[0] if survivors else None)
        selected_check(p, fit, values)
        total += candidates
        gates.append(fit['evaluation']['gate_passed'])
        results.append({'index': i, 'candidate_checks': candidates, 'independent_seconds': elapsed,
                        'status_bytes_sha256': fit['statuses_sha256'], 'survivor_count': len(survivors),
                        'gate_passed': gates[-1]})
        journal.write_text(json.dumps({'result_sha256': check.sha(path), 'completed': results}, indent=2) + '\n', encoding='utf-8')
        print('Audit plant', i, 'ALL', candidates, 'statuses agree; survivor count', len(survivors), flush=True)
    assert report['candidate_tests'] == total and report['full_scans_completed'] == sum(r['candidate_checks'] > 0 for r in results)
    assert report['positive_gate_passed'] == all(gates[:8])
    assert report['target_fits'] == report['real_control_fits'] == report['language_fits'] == 0
    assert report['analysis_symbols_loaded_for_integrity_only'] == 1036
    output = ROOT / 'results/source_linear_audit.json'
    assert not output.exists()
    audit = {'schema': 'eyes-source-linear-audit-v1', 'result_sha256': check.sha(path),
             'auditor_sha256': check.sha(Path(__file__)), 'preflight_checker_sha256': check.sha(Path(check.__file__)),
             'independent_candidate_checks': total, 'plants': results,
             'positive_gate_passed': all(gates[:8]), 'target_fits': 0, 'real_control_fits': 0,
             'scope': 'Exact known-source synthetic recovery/projection checks, not Noita plaintext or historical mechanism.',
             'limitation': 'Same-agent independent reverse-pivot/direct-equation implementation; HTTPS/source and local execution trust remain.'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N53 full independent source/wheel/key/ALL-offset audit')
    print('Audit SHA256:', check.sha(output))


if __name__ == '__main__':
    main()
