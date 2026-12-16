"""Independent encoding, physical-wheel, spectral and DRUP audit; no solver."""
import hashlib
import itertools
import json
import math
import random
import sys
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.keystream_sat.proof import verify, ProofError

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102730


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prefixes(raw):
    return {n: row[:len(row) * 2 // 3] for n, row in raw.items()}


def rebuild(raw, n, cap):
    width = max(map(len, raw.values()))
    rows = [[1 + n * c + x for x in range(n)] for c in range(n)]
    clocks = [[1 + n * n + n * i + k for k in range(n)] for i in range(width)]
    groups = rows + [[rows[c][x] for c in range(n)] for x in range(n)] + clocks
    top, clauses, aux_groups = n * n + width * n, [], []
    for literals in groups:
        flags = list(range(top + 1, top + n))
        top += n - 1
        clauses.append(list(literals))
        for j in range(n - 1):
            clauses.append([-literals[j], flags[j]])
            if j:
                clauses.append([-flags[j - 1], flags[j]])
                clauses.append([-literals[j], -flags[j - 1]])
        clauses.append([-literals[-1], -flags[-1]])
        aux_groups.append((literals, flags))
    clauses.append([rows[0][0]])
    clauses.append([rows[1][x] for x in range(1, n // 2 + 1)])
    for name in sorted(raw):
        for i, c in enumerate(raw[name]):
            for x in range(n):
                possible = [clocks[i][(-x + p) % n] for p in range(cap)]
                clauses.append([-rows[c][x]] + possible)
    text = f'p cnf {top} {len(clauses)}\n' + ''.join(' '.join(map(str, row)) + ' 0\n' for row in clauses)
    return clauses, text, rows, clocks, aux_groups, top


def witness(raw, q, keys, n, cap):
    assert sorted(q) == list(range(n)) and q[0] == 0 and 1 <= q[1] <= n // 2
    assert len(keys) >= max(map(len, raw.values()))
    order = sorted(range(n), key=q.__getitem__)
    for row in raw.values():
        for i, c in enumerate(row):
            wheel = deque(order)
            wheel.rotate(keys[i])
            assert 0 <= keys[i] < n and wheel.index(c) < cap


def true_cnf_assignment(raw, q, keys, n, cap):
    clauses, _, rows, clocks, groups, top = rebuild(raw, n, cap)
    truth = [False] * (top + 1)
    for c, p in enumerate(q):
        truth[rows[c][p]] = True
    for i, row in enumerate(clocks):
        truth[row[keys[i]]] = True
    for literals, flags in groups:
        for j, flag in enumerate(flags):
            truth[flag] = any(truth[x] for x in literals[:j + 1])
    assert all(any(truth[abs(x)] == (x > 0) for x in row) for row in clauses)


def normalize(q, keys, n, cap):
    positions = [(x - q[0]) % n for x in q]
    phases = [(k + q[0]) % n for k in keys]
    flipped = positions[1] > n // 2
    if flipped:
        positions = [(-x) % n for x in positions]
        phases = [(cap - 1 - k) % n for k in phases]
    return positions, phases, flipped


def audit_hint(hint, raw, n, cap):
    weights = np.full((n, n), .01)
    for i in range(max(map(len, raw.values()))):
        labels = sorted({row[i] for row in raw.values() if i < len(row)})
        for a in labels:
            for b in labels:
                if a != b:
                    weights[a, b] += 1.
    degree = weights.sum(axis=1)
    matrix = weights / np.sqrt(degree[:, None] * degree[None, :])
    assert hashlib.sha256(matrix.astype('<f8').tobytes()).hexdigest() == hint['matrix_sha256']
    actual = np.linalg.eigvalsh(matrix)
    assert np.allclose(actual, hint['eigenvalues'], atol=1e-8)
    vectors = [np.array(x) for x in hint['vectors']]
    for vector, value in zip(vectors, actual[[-2, -3]]):
        assert len(vector) == n and np.max(np.abs(matrix @ vector - value * vector)) < 1e-7
        assert abs(np.linalg.norm(vector) - 1) < 1e-7
    angles = [math.atan2(b, a) for a, b in zip(*vectors)]
    order = sorted(range(n), key=lambda c: (angles[c], c))
    q, _, _ = normalize([order.index(c) for c in range(n)], [], n, cap)
    assert q == hint['q']
    expected = []
    for i in range(max(map(len, raw.values()))):
        labels = [row[i] for row in raw.values() if i < len(row)]
        scores = [sum((q[c] + k) % n < cap for c in labels) for k in range(n)]
        expected.append(scores.index(max(scores)))
    assert hint['phases'] == expected


def suffix(raw, q, keys):
    known = good = missing = 0
    order = sorted(range(83), key=q.__getitem__)
    for row in raw.values():
        for i in range(len(row) * 2 // 3, len(row)):
            if i >= len(keys):
                missing += 1
            else:
                known += 1
                wheel = deque(order)
                wheel.rotate(keys[i])
                good += wheel.index(row[i]) < 30
    assert known == 131 and missing == 217
    return {'with_trained_phase': known, 'supported_by_frozen_key': good, 'UNIDENTIFIED_K': missing, 'total_suffix_cells': known + missing}


def audit_fit(fit, raw, n, cap, full_raw=None):
    cnf, text, _, _, _, variables = rebuild(raw, n, cap)
    assert hashlib.sha256(text.encode()).hexdigest() == fit['cnf_sha256']
    assert fit['variables'] == variables and fit['clauses'] == len(cnf)
    assert fit['solver'] == 'Glucose3' and fit['python_sat_version'] == '1.9.dev17'
    assert fit['native_proof_enabled'] is False
    assert fit['conflict_budget'] == 20000 and fit['wall_limit_seconds'] == 120
    audit_hint(fit['hint'], raw, n, cap)
    if fit['status'] == 'SAT':
        witness(raw, fit['q'], fit['keystream'], n, cap)
        true_cnf_assignment(raw, fit['q'], fit['keystream'], n, cap)
        if full_raw is not None:
            assert digest({'q': fit['q'], 'keystream': fit['keystream']}) == fit['key_sha256']
            assert fit['suffix_diagnostic'] == suffix(full_raw, fit['q'], fit['keystream'])
        return {'status': 'SAT_WITNESS_VERIFIED'}
    if fit['status'] == 'UNKNOWN':
        assert 'q' not in fit and 'keystream' not in fit
        return {'status': 'UNKNOWN_RETAINED'}
    assert fit['status'] == 'UNSAT_UNVERIFIED'
    if 'proof_path' in fit:
        path = ROOT / fit['proof_path']
        assert path.parent == HERE / 'artifacts' and file_hash(path) == fit['proof_sha256']
        assert (ROOT / fit['cnf_path']).read_bytes() == text.encode()
        lines = path.read_text().splitlines()
    else:
        lines = fit['proof_lines']
    assert fit['proof_origin'] == 'pure_python_DPLL_RUP_candidate;requires_independent_check'
    production = fit['certificate_production']
    assert production['node_budget'] == 20000 and production['wall_limit_seconds'] == 120
    if production['status'] != 'DRUP_CANDIDATE':
        return {'status': 'UNVERIFIED_UNSAT', 'reason': production['status']}
    try:
        result = verify(cnf, lines)
    except ProofError as error:
        return {'status': 'UNVERIFIED_UNSAT', 'reason': str(error)}
    return {'status': 'UNSAT_PROOF_VERIFIED', 'proof': result}


def tiny_data(i):
    rng = random.Random(SEED + i)
    cap = i % 2 + 1
    if i == 0:
        return 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
    if i < 32:
        return cap, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    q, phases = rng.sample(range(5), 5), [rng.randrange(5) for _ in range(7)]
    order = sorted(range(5), key=q.__getitem__)
    raw = {}
    for name in ('A', 'B'):
        row = []
        for phase in phases:
            wheel = deque(order)
            wheel.rotate(phase)
            row.append(wheel[rng.randrange(cap)])
        raw[name] = row
    return cap, raw


def exact_compatibility(raw, n, cap):
    columns = [{row[i] for row in raw.values() if i < len(row)} for i in range(max(map(len, raw.values())))]
    for order in itertools.permutations(range(n)):
        doubled = order + order
        windows = [set(doubled[i:i + cap]) for i in range(n)]
        if all(any(column <= allowed for allowed in windows) for column in columns):
            return True
    return False


def audit_gates(gates):
    assert len(gates['tiny']) == 64 and len(gates['cycles']) == 32 and len(gates['boolean']) == 64
    sat_count = unsat_count = 0
    for i, stored in enumerate(gates['tiny']):
        cap, raw = tiny_data(i)
        assert stored['cap'] == cap and stored['raw'] == raw
        expected = exact_compatibility(raw, 5, cap)
        assert stored['oracle_sat'] == expected
        result = audit_fit(stored['fit'], raw, 5, cap)
        assert result['status'] == ('SAT_WITNESS_VERIFIED' if expected else 'UNSAT_PROOF_VERIFIED')
        sat_count += expected
        unsat_count += not expected
    for i, stored in enumerate(gates['cycles']):
        n = 5 if i < 16 else 7
        order = random.Random(SEED + 100 + i).sample(range(n), n)
        raw = {'A': order, 'B': order[1:] + order[:1]}
        q, _, _ = normalize([order.index(c) for c in range(n)], [], n, 2)
        assert stored['n'] == n and stored['raw_sha256'] == digest(raw) and stored['planted_q'] == q
        assert audit_fit(stored['fit'], raw, n, 2)['status'] == 'SAT_WITNESS_VERIFIED'
        assert stored['fit']['q'] == q
        assert stored['frozen_difference_sha256'] == digest([[(q[b] - q[a]) % n for b in range(n)] for a in range(n)])
    for i, stored in enumerate(gates['boolean']):
        rng = random.Random(SEED + 200 + i)
        if i < 32:
            cnf = [[v if rng.randrange(2) else -v for v in rng.sample(range(1, 7), 3)] for _ in range(24)]
        else:
            cnf = [[-v if a & (1 << (v - 1)) else v for v in range(1, 7)] for a in range(64)]
            if i % 2:
                cnf.pop()
            rng.shuffle(cnf)
        satisfying = [a for a in range(64) if all(any(bool(a & (1 << (abs(x) - 1))) == (x > 0) for x in row) for row in cnf)]
        assert stored['clauses_sha256'] == digest(cnf) and stored['sat'] == bool(satisfying)
        if not satisfying:
            production = stored['certificate_production']
            assert production['status'] == 'DRUP_CANDIDATE' and production['node_budget'] == 20000
            verify(cnf, stored['proof_lines'])
            invalid = [line for line in stored['proof_lines'] if line.strip() != '0']
        else:
            invalid = [(' -1' if satisfying[0] & 1 else '1') + ' 0', '0']
        try:
            verify(cnf, invalid)
        except ProofError:
            pass
        else:
            raise AssertionError('invalid proof accepted')
        assert stored['invalid_proof_rejected']
    return {'tiny_sat': sat_count, 'tiny_unsat_proofs': unsat_count, 'cycle_exact_q': 32,
            'Boolean_truth_table_cases': 64, 'invalid_proof_negatives': 64}


def full_data(i):
    rng = random.Random(SEED + 300 + i)
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83)]
    for _ in range(max(LENGTHS) - 1):
        keys.append((keys[-1] + rng.randrange(30, 54)) % 83)
    plain = {n: [rng.randrange(30) for _ in range(length)] for n, length in zip(NAMES, LENGTHS)}
    order = sorted(range(83), key=q.__getitem__)
    wheels = []
    for k in keys:
        wheel = deque(order)
        wheel.rotate(k)
        wheels.append(wheel)
    raw = {n: [wheels[j][p] for j, p in enumerate(row)] for n, row in plain.items()}
    return q, keys, plain, raw


def main():
    path = ROOT / 'results/keystream_sat.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-keystream-global-sat-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_symbols'] == 688 and report['suffix_symbols'] == 348
    assert report['cap'] == 30 and report['language_fits'] == 0
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    audit = {'schema': 'eyes-keystream-global-sat-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)), 'proof_checker_sha256': file_hash(HERE / 'proof.py'),
             'gates': audit_gates(report['gates']), 'full_plants': [], 'target_admitted': report['target_admitted'],
             'scope': 'Only shared83q/arbitrary synchronousK/contiguousL<=30/allfirstsymbols,not solution.'}
    assert len(report['full_plants']) == 8
    for i, stored in enumerate(report['full_plants']):
        q, keys, plain, raw = full_data(i)
        assert stored['index'] == i and stored['planted_q'] == q and stored['planted_keystream'] == keys
        assert stored['raw_sha256'] == digest(raw) and stored['plain_sha256'] == digest(plain)
        assert stored['planted_key_sha256'] == digest({'q': q, 'keystream': keys})
        cq, ck, flipped = normalize(q, keys, 83, 30)
        assert stored['normalized_q'] == cq and stored['gauge_reflected'] == flipped
        true_cnf_assignment(prefixes(raw), cq, ck, 83, 30)
        witness(prefixes(raw), cq, ck, 83, 30)
        assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
        fitted = audit_fit(stored['fit'], prefixes(raw), 83, 30, raw)
        assert stored['passed'] == (stored['fit']['status'] == 'SAT')
        if stored['passed']:
            assert stored['exact_normalized_planted_q'] == (stored['fit']['q'] == cq)
        audit['full_plants'].append(fitted)
    admitted = all(x['passed'] for x in report['full_plants'])
    assert admitted == report['target_admitted']
    if admitted:
        audit['target'] = audit_fit(report['target'], prefixes(corpus), 83, 30, corpus)
        audit['controls'] = []
        assert len(report['controls']) == 16 and report['run_status'] == 'finished;independent audit pending'
        for i, control in enumerate(report['controls']):
            permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
            raw = {n: [permutation[x] for x in row] for n, row in corpus.items()}
            assert control['index'] == i and control['permutation_sha256'] == digest(permutation)
            assert control['raw_sha256'] == digest(raw)
            audit['controls'].append(audit_fit(control['fit'], prefixes(raw), 83, 30, raw))
    else:
        assert 'target' not in report and report['controls'] == []
        assert report['run_status'] == 'finished;capability gate incomplete;no target/control fits'
    output = ROOT / 'results/keystream_sat_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('Full-size gates:', [x['status'] for x in audit['full_plants']])
    print('Target admitted:', admitted)
    if admitted:
        print('Target audit:', audit['target'])
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
