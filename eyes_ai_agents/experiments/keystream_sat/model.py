"""Exact one-hot circular-window encoding and one frozen spectral SAT hint."""
import hashlib
import time
import threading

import numpy as np
import pysat
from pysat.solvers import Glucose3
from experiments.keystream_sat.certificate import derive


def build(raw, n, cap):
    width = max(map(len, raw.values()))
    q = [[c * n + x + 1 for x in range(n)] for c in range(n)]
    phases = [[n * n + i * n + k + 1 for k in range(n)] for i in range(width)]
    clauses, groups = [], []
    variables = n * (n + width)

    def exactly_one(row):
        nonlocal variables
        clauses.append(row.copy())
        auxiliary = list(range(variables + 1, variables + len(row)))
        variables += len(auxiliary)
        for i, aux in enumerate(auxiliary):
            clauses.append([-row[i], aux])
            if i:
                clauses.extend(([-auxiliary[i - 1], aux], [-row[i], -auxiliary[i - 1]]))
        if auxiliary:
            clauses.append([-row[-1], -auxiliary[-1]])
        groups.append((row, auxiliary))

    for row in q:
        exactly_one(row)
    for x in range(n):
        exactly_one([q[c][x] for c in range(n)])
    for row in phases:
        exactly_one(row)
    clauses.extend(([q[0][0]], q[1][1:n // 2 + 1]))
    for name in sorted(raw):
        for i, c in enumerate(raw[name]):
            for x in range(n):
                clauses.append([-q[c][x]] + [phases[i][(p - x) % n] for p in range(cap)])
    return {'clauses': clauses, 'q': q, 'phases': phases, 'variables': variables, 'groups': groups}


def dimacs(encoding):
    clauses = encoding['clauses']
    header = f"p cnf {encoding['variables']} {len(clauses)}\n"
    return header + ''.join(' '.join(map(str, row)) + ' 0\n' for row in clauses)


def normalize(q, keys, n, cap):
    origin = q[0]
    result = [(x - origin) % n for x in q]
    phases = [(k + origin) % n for k in keys]
    reflected = result[1] > n // 2
    if reflected:
        result = [-x % n for x in result]
        phases = [(cap - 1 - k) % n for k in phases]
    return result, phases, reflected


def true_assignment(encoding, q, keys):
    selected = {encoding['q'][c][p] for c, p in enumerate(q)}
    selected.update(row[keys[i]] for i, row in enumerate(encoding['phases']))
    for row, auxiliary in encoding['groups']:
        active = False
        for x, aux in zip(row, auxiliary):
            active = active or x in selected
            if active:
                selected.add(aux)
    assert all(any((x in selected) if x > 0 else (-x not in selected) for x in row) for row in encoding['clauses'])
    return selected


def hint(raw, n, cap):
    weights = np.full((n, n), .01)
    for i in range(max(map(len, raw.values()))):
        labels = sorted({row[i] for row in raw.values() if i < len(row)})
        for c in labels:
            for d in labels:
                if c != d:
                    weights[c, d] += 1.
    degrees = weights.sum(axis=1)
    matrix = weights / np.sqrt(degrees[:, None] * degrees[None, :])
    values, vectors = np.linalg.eigh(matrix)
    first, second = vectors[:, -2], vectors[:, -3]
    angles = np.arctan2(second, first)
    order = sorted(range(n), key=lambda c: (float(angles[c]), c))
    positions = [order.index(c) for c in range(n)]
    positions, _, _ = normalize(positions, [], n, cap)
    phases = []
    for i in range(max(map(len, raw.values()))):
        observed = [row[i] for row in raw.values() if i < len(row)]
        phases.append(max(range(n), key=lambda k: (sum((positions[c] + k) % n < cap for c in observed), -k)))
    return {'q': positions, 'phases': phases, 'eigenvalues': values.tolist(),
            'vectors': [first.tolist(), second.tolist()],
            'matrix_sha256': hashlib.sha256(matrix.astype('<f8').tobytes()).hexdigest()}


def solve(raw, n, cap, conflict_budget=20000, seconds=120):
    assert pysat.__version__ == '1.9.dev17'
    encoding = build(raw, n, cap)
    preference = hint(raw, n, cap)
    phases = [v if x == preference['q'][c] else -v for c, row in enumerate(encoding['q']) for x, v in enumerate(row)]
    phases.extend(v if k == preference['phases'][i] else -v for i, row in enumerate(encoding['phases']) for k, v in enumerate(row))
    with Glucose3(bootstrap_with=encoding['clauses'], with_proof=False) as solver:
        solver.set_phases(phases)
        solver.conf_budget(conflict_budget)
        timer = threading.Timer(seconds, solver.interrupt)
        started = time.monotonic()
        timer.start()
        try:
            status = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
            timer.join()
        result = {'status': 'SAT' if status is True else 'UNSAT_UNVERIFIED' if status is False else 'UNKNOWN',
                  'solver': 'Glucose3', 'python_sat_version': pysat.__version__,
                  'conflict_budget': conflict_budget, 'wall_limit_seconds': seconds,
                  'wall_seconds': time.monotonic() - started, 'statistics': solver.accum_stats(),
                  'cnf_sha256': hashlib.sha256(dimacs(encoding).encode()).hexdigest(),
                  'variables': encoding['variables'], 'clauses': len(encoding['clauses']), 'hint': preference}
        result['native_proof_enabled'] = False
        if status is True:
            positive = {x for x in solver.get_model() if x > 0}
            result['q'] = [next(x for x, v in enumerate(row) if v in positive) for row in encoding['q']]
            result['keystream'] = [next(k for k, v in enumerate(row) if v in positive) for row in encoding['phases']]
        elif status is False:
            candidate = derive(encoding['clauses'])
            result['proof_lines'] = candidate.pop('proof_lines')
            result['certificate_production'] = candidate
            result['proof_origin'] = 'pure_python_DPLL_RUP_candidate;requires_independent_check'
    return result
