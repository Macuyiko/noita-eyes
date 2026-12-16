"""N66 independent directed-coordinate/eigen-residual/integer-dual audit."""
import cmath
import gzip
import hashlib
import itertools
import json
import math
import random
import sys
import unicodedata
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i):
    return int.from_bytes(hashlib.sha256(f'N66|2026102966|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def normalized(q):
    n = len(q)
    origin, scale = q[0], pow((q[1] - q[0]) % n, -1, n)
    return [((p - origin) * scale) % n for p in q]


def prefix(raw):
    return {name: row[:len(row) * 2 // 3] for name, row in raw.items()}


def transition_counts(raw, n):
    result = [[0] * n for _ in range(n)]
    for row in raw.values():
        for left, right in zip([0] + row[:-1], row):
            result[left][right] += 1
    return result


def profile(matrix, q):
    n, codes = len(q), Counter()
    for left, row in enumerate(matrix):
        for right, weight in enumerate(row):
            if weight:
                codes[(q[right] - q[left]) % n] += int(weight)
    hist = [codes[d] for d in range(n)]
    return {'histogram': hist, 'product': str(math.prod(c ** c for c in hist if c)), 'support': len(codes)}


def phase_costs(points, n, slots):
    result = []
    for z in points:
        row = []
        for position in slots:
            angle = 2 * math.pi * position / n
            root = complex(math.cos(angle), math.sin(angle))
            value = abs(z - root) ** 2
            row.append(int(math.floor(value * 1000000 + .5)))
        result.append(row)
    return result


def certify(costs, assignment):
    n = len(costs)
    assert len(assignment) == n and sorted(assignment) == list(range(n))
    matrix = np.asarray(costs, dtype=np.int64)
    inverse = [assignment.index(c) for c in range(n)]
    ordered = matrix[inverse]
    weights = ordered - np.diag(ordered)[:, None]
    potential = np.zeros(n, dtype=np.int64)
    for _ in range(n):
        proposed = np.minimum(potential, np.min(potential[:, None] + weights, axis=0))
        if np.array_equal(proposed, potential):
            break
        potential = proposed
    else:
        raise AssertionError('improving assignment cycle')
    row_duals = np.array([matrix[r, c] - potential[c] for r, c in enumerate(assignment)], dtype=np.int64)
    assert np.all(row_duals[:, None] + potential[None, :] <= matrix)
    primal = sum(int(matrix[r, c]) for r, c in enumerate(assignment))
    assert primal == int(row_duals.sum() + potential.sum())
    return {'primal': primal, 'row_duals': row_duals.tolist(), 'column_duals': potential.tolist()}


def eigen_guard(operator, value, vector):
    n = len(operator)
    assert len(vector) == n
    assert abs(sum(abs(z) ** 2 for z in vector) - 1) < 1e-8
    residual = max(abs(sum(operator[u][v] * vector[v] for v in range(n)) - value * vector[u]) for u in range(n))
    assert residual < 1e-8
    return residual


def scope(calls, n):
    assert 0 <= calls <= n - 1


def validate_fit(matrix, fit):
    n = len(matrix)
    assert fit['n'] == n and fit['counts'] == matrix and fit['eigensystem_calls'] == 1
    assert fit['status'] in ('FINISHED_SPECTRAL_CANDIDATES', 'UNKNOWN_NO_USABLE_EIGENVECTOR')
    operator = [[(weight + 1 / n) / (sum(row) + 1) for weight in row] for row in matrix]
    records = fit['records']
    assert [r['index'] for r in records] == list(range(n))
    values = [complex(*r['eigenvalue']) for r in records]
    constant = min(range(n), key=lambda i: (abs(values[i] - 1), i))
    assert fit['constant_index'] == constant
    residuals, duals = [], []
    for record, value in zip(records, values):
        vector = [complex(*z) for z in record['vector']]
        residuals.append(eigen_guard(operator, value, vector))
        if record['index'] == constant:
            assert record['status'] == 'DISCARDED_CONSTANT_PAIR'
        elif min(map(abs, vector)) < 1e-12:
            assert record['status'] == 'SKIPPED_ZERO_COMPONENT'
        else:
            assert record['status'] == 'CANDIDATE_KEY'
            anchor = (vector[0] / abs(vector[0])).conjugate()
            points = [(z / abs(z)) * anchor for z in vector]
            costs = phase_costs(points[1:], n, list(range(1, n)))
            assert digest(costs) == record['cost_sha256']
            dual = certify(costs, record['assignment'])
            assert dual['primal'] == record['assignment_cost']
            q = normalized([0] + [x + 1 for x in record['assignment']])
            assert q == record['q'] and q[:2] == [0, 1] and sorted(q) == list(range(n))
            assert profile(matrix, q) == record['profile']
            duals.append({'eigenpair': record['index'], **dual})
    # Additional low-order spectral accounting, not a certificate of all global q.
    assert abs(sum(values) - sum(operator[i][i] for i in range(n))) < 1e-7
    assert abs(sum(v * v for v in values) - sum(operator[i][j] * operator[j][i] for i in range(n) for j in range(n))) < 1e-7
    candidates = [r for r in records if r['status'] == 'CANDIDATE_KEY']
    assert fit['assignment_calls'] == len(candidates)
    scope(fit['assignment_calls'], n)
    if candidates:
        selected = sorted(candidates, key=lambda x: (-int(x['profile']['product']), tuple(x['q']), x['index']))[0]
        assert fit['selected_index'] == selected['index'] and fit['status'] == 'FINISHED_SPECTRAL_CANDIDATES'
    else:
        assert fit['selected_index'] is None and fit['status'] == 'UNKNOWN_NO_USABLE_EIGENVECTOR'
    return {'max_eigen_residual': max(residuals), 'duals': duals}


def source_values():
    path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    lines = path.read_bytes().decode('utf-8-sig').splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith('*** START OF ') and line.rstrip().endswith('***')]
    stops = [i for i, line in enumerate(lines) if line.startswith('*** END OF ') and line.rstrip().endswith('***')]
    assert len(starts) == len(stops) == 1
    text = ''.join(c for c in unicodedata.normalize('NFC', '\n'.join(lines[starts[0] + 1:stops[0]])).lower() if 'a' <= c <= 'z')
    assert len(text) == 332392 and hashlib.sha256(text.encode()).hexdigest() == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    return [ord(c) - 97 for c in text]


def fixture(i, values, control):
    rng = random.Random(number('key', i))
    q = [0] + rng.sample(range(1, 83), 82)
    steps = rng.sample(range(1, 83), 26)
    if i < 4:
        frequencies = [values.count(c) for c in range(26)]
        text = random.Random(number('plain', i)).choices(list(range(26)), weights=frequencies, k=1036)
        offset = None
    else:
        offset = 120000 + 5000 * (i - 4)
        text = values[offset:offset + 1036]
    plain, at = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = text[at:at + length]
        at += length
    if control:
        rng = random.Random(number('shuffle', i))
        for name in NAMES:
            cut = len(plain[name]) * 2 // 3
            before, after = plain[name][:cut], plain[name][cut:]
            rng.shuffle(before)
            rng.shuffle(after)
            plain[name] = before + after
    inverse = {p: c for c, p in enumerate(q)}
    raw = {}
    for name, letters in plain.items():
        row, previous = [], 0
        for letter in letters:
            current = inverse[(q[previous] + steps[letter]) % 83]
            row.append(current)
            previous = current
        raw[name] = row
    return {'index': i, 'kind': 'control' if control else 'positive', 'plain_kind': 'IID' if i < 4 else 'BOOK',
            'source_offset': offset, 'q': q, 'normalized_q': normalized(q), 'increments': steps, 'plain': plain,
            'raw': raw, 'key_sha256': digest({'q': q, 'increments': steps}), 'plain_sha256': digest(plain), 'raw_sha256': digest(raw)}


def diagnose(raw, fit, true_q):
    matrix = transition_counts(prefix(raw), 83)
    truth = profile(matrix, true_q)
    if fit['status'] != 'FINISHED_SPECTRAL_CANDIDATES':
        return {'q_matches': 0, 'training_support': None, 'suffix_membership': None, 'true_profile': truth, 'gate': False}
    selected = fit['records'][fit['selected_index']]
    q, counts = selected['q'], selected['profile']['histogram']
    support = {i for i, c in enumerate(counts) if c}
    successes = 0
    for name, row in raw.items():
        previous = 0
        for t, current in enumerate(row):
            if t >= len(row) * 2 // 3:
                successes += ((q[current] - q[previous]) % 83) in support
            previous = current
    matches = sum(a == b for a, b in zip(q, true_q))
    return {'q_matches': matches, 'training_support': len(support), 'suffix_membership': successes,
            'true_profile': truth, 'gate': matches == 83 and len(support) <= 26 and successes >= 314}


def ideal_fixture(i):
    n = (5 if i % 2 == 0 else 7) if i < 16 else 83
    rng = random.Random(number('ideal', i))
    q = [0] + rng.sample(range(1, n), n - 1)
    steps = rng.sample(range(1, n), 3)
    inverse = {p: c for c, p in enumerate(q)}
    matrix = [[0] * n for _ in range(n)]
    for u in range(n):
        for d, w in zip(steps, (1, 2, 4)):
            matrix[u][inverse[(q[u] + d) % n]] += w
    return {'index': i, 'n': n, 'q': q, 'increments': steps, 'weights': [1, 2, 4], 'counts': matrix}


def check_ideal(fixture, fit):
    assert fixture == ideal_fixture(fixture['index'])
    n, q = fixture['n'], fixture['q']
    # Direct exact-coordinate Fourier identity for EVERY field frequency.
    for k in range(n):
        v = [cmath.exp(2j * math.pi * k * q[c] / n) for c in range(n)]
        value = (sum(w * cmath.exp(2j * math.pi * k * d / n) for d, w in zip(fixture['increments'], fixture['weights'])) + (1 if k == 0 else 0)) / 8
        for u in range(n):
            actual = sum((fixture['counts'][u][j] + 1 / n) * v[j] / 8 for j in range(n))
            assert abs(actual - value * v[u]) < 1e-10
    audit = validate_fit(fixture['counts'], fit)
    assert fit['records'][fit['selected_index']]['q'] == normalized(q)
    return audit


def negative_tests():
    failures = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            failures.append(name)
            return
        raise AssertionError(name + ' accepted')
    reject('wrong_eigenpair', lambda: eigen_guard([[0, 1], [1, 0]], 1, [1 / math.sqrt(2), -1 / math.sqrt(2)]))
    reject('invalid_assignment', lambda: certify([[0, 1], [1, 0]], [0, 0]))
    reject('nonoptimal_assignment', lambda: certify([[0, 2], [2, 0]], [1, 0]))
    def wrong_cost():
        assert phase_costs([1 + 0j], 5, [0]) == [[1]]
    reject('wrong_phase_cost', wrong_cost)
    def wrong_score():
        assert profile([[0, 2], [1, 0]], [0, 1])['product'] == '1'
    reject('wrong_profile_score', wrong_score)
    def wrong_gauge():
        assert normalized([2, 4, 1, 3, 0]) == [2, 4, 1, 3, 0]
    reject('wrong_affine_gauge', wrong_gauge)
    reject('assignment_budget_overrun', lambda: scope(83, 83))
    def suffix_leak():
        raw = {'A': [1, 2, 3, 4, 0, 1]}
        assert transition_counts(raw, 5) == transition_counts(prefix(raw), 5)
    reject('suffix_leak', suffix_leak)
    return failures


def main():
    path = ROOT / 'results/harmonic_autokey.json'
    result = json.loads(path.read_text())
    for name, h in result['hashes'].items():
        assert sha(ROOT / name) == h
    pre_path = ROOT / 'results/harmonic_autokey_preflight.json'
    pre = json.loads(pre_path.read_text())
    assert pre['negative_fixtures'] == negative_tests()
    assert len(pre['ideal']) == 20 and len(pre['assignment_fixtures']) == 32 and len(pre['profile_fixtures']) == 16
    dual_records = []
    for i, item in enumerate(pre['ideal']):
        assert item['fixture']['index'] == i
        checked = check_ideal(item['fixture'], item['fit'])
        dual_records.append({'kind': 'ideal', 'index': i, **checked})
    for i, item in enumerate(pre['assignment_fixtures']):
        m, rng = 2 + i % 6, random.Random(number('assignment', i))
        points = [cmath.exp(1j * rng.uniform(-math.pi, math.pi)) for _ in range(m)]
        costs = phase_costs(points, m, list(range(m)))
        assert costs == item['costs']
        best = min(sum(costs[r][q[r]] for r in range(m)) for q in itertools.permutations(range(m)))
        assert best == item['oracle_minimum'] == certify(costs, item['assignment'])['primal']
    for i, item in enumerate(pre['profile_fixtures']):
        rng, raw = random.Random(number('profile', i)), {}
        for name, length in (('A', 20), ('B', 21)):
            row, previous = [], 0
            for _ in range(length):
                current = rng.choice([c for c in range(5) if c != previous])
                row.append(current)
                previous = current
            raw[name] = row
        assert raw == item['raw']
        matrix = transition_counts(raw, 5)
        expected = []
        for q in itertools.permutations(range(5)):
            observed = Counter((q[c] - q[p]) % 5 for row in raw.values() for p, c in zip([0] + row[:-1], row))
            product = math.prod(c ** c for c in observed.values())
            assert str(product) == profile(matrix, q)['product'] == profile(matrix, normalized(q))['product']
            expected.append(str(product))
        assert expected == item['oracle_products']
    values, statuses, calls, keys = source_values(), Counter(), 0, []
    assert [(x['kind'], x['index']) for x in result['tests']] == [(kind, i) for kind in ('positive', 'control') for i in range(8)]
    for entry in result['tests']:
        location = ROOT / entry['artifact']
        assert sha(location) == entry['sha256']
        payload = json.loads(gzip.decompress(location.read_bytes()))
        expected = fixture(entry['index'], values, entry['kind'] == 'control')
        assert expected == payload['fixture']
        raw, fit = expected['raw'], payload['fit']
        assert tuple(map(len, raw.values())) == LENGTHS
        assert all(a != b for row in raw.values() for a, b in zip([0] + row[:-1], row))
        for name, row in raw.items():
            for t, (a, b) in enumerate(zip([0] + row[:-1], row)):
                assert (expected['q'][b] - expected['q'][a]) % 83 == expected['increments'][expected['plain'][name][t]]
        coverage = len({c for row in prefix(raw).values() for c in row})
        if coverage < 83:
            assert fit == {'status': 'UNKNOWN_COVERAGE', 'prefix_raw_coverage': coverage, 'assignment_calls': 0, 'eigensystem_calls': 0}
        else:
            checked = validate_fit(transition_counts(prefix(raw), 83), fit)
            dual_records.append({'kind': entry['kind'], 'index': entry['index'], **checked})
        diagnostic = diagnose(raw, fit, expected['normalized_q'])
        assert payload['diagnostic'] == diagnostic and entry['gate'] == diagnostic['gate']
        if entry['kind'] == 'positive':
            keys.append(expected['key_sha256'])
        else:
            positive = fixture(entry['index'], values, False)
            assert expected['key_sha256'] == positive['key_sha256']
            for name in NAMES:
                cut = len(raw[name]) * 2 // 3
                assert Counter(expected['plain'][name][:cut]) == Counter(positive['plain'][name][:cut])
                assert Counter(expected['plain'][name][cut:]) == Counter(positive['plain'][name][cut:])
        statuses[fit['status']] += 1
        calls += fit['assignment_calls']
        print('Audited harmonic', entry['kind'], entry['index'], diagnostic['q_matches'], diagnostic['training_support'], flush=True)
    assert len(set(keys)) == 8 and calls == result['assignment_calls'] <= 1312
    passed = all(x['gate'] for x in result['tests'] if x['kind'] == 'positive')
    assert result['recovery_gate'] == ('PASS_STRUCTURAL_Q_ONLY' if passed else 'FAILED_RECOVERY_GATE')
    assert result['target_fits'] == result['language_fits'] == result['target_transition_cells'] == 0
    assert result['analysis_cells_loaded'] == 1036
    proof_path = ROOT / 'results/harmonic_autokey_duals.json.gz'
    output = ROOT / 'results/harmonic_autokey_audit.json'
    assert not output.exists() and not proof_path.exists()
    proof_path.write_bytes(gzip.compress(json.dumps(dual_records, separators=(',', ':')).encode(), mtime=0))
    audit = {'status': 'PASS_EIGENPAIR_INTEGER_ASSIGNMENT_AND_RECOVERY_BOUNDARY_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'duals_sha256': sha(proof_path),
             'ideal_operators': 20, 'finite_sample_fits': 16, 'assignment_calls': calls, 'fit_status_counts': dict(statuses),
             'recovery_gate': result['recovery_gate'], 'negative_fixtures': negative_tests(),
             'scope': 'Every returned eigenpair residual, integer assignment optimum, candidate score/selection and source/key/suffix/control replay. Numerical eigensystem completeness relies additionally on bound library/source execution; no global q optimum, meaningful letters or actual Noita fit claimed.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N66 independent spectral/assignment audit', sha(output))


if __name__ == '__main__':
    main()
