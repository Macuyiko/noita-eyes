"""N66 directed harmonic key reconstruction, raw prefix only, no truth access."""
import hashlib
import json
import math
import numpy as np
from scipy.optimize import linear_sum_assignment


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def canon(q, n):
    inverse = pow((q[1] - q[0]) % n, -1, n)
    return [((p - q[0]) * inverse) % n for p in q]


def counts(raw, n):
    result = np.zeros((n, n), dtype=np.int64)
    for row in raw.values():
        previous = 0
        for current in row:
            result[previous, current] += 1
            previous = current
    return result


def profile(matrix, q):
    n, hist = len(q), [0] * len(q)
    for u in range(n):
        for v in range(n):
            hist[(q[v] - q[u]) % n] += int(matrix[u, v])
    score = math.prod(c ** c for c in hist if c)
    return {'histogram': hist, 'product': str(score), 'support': sum(c > 0 for c in hist)}


def cost_matrix(points, n, slots):
    roots = [complex(math.cos(2 * math.pi * r / n), math.sin(2 * math.pi * r / n)) for r in slots]
    return np.array([[math.floor(1e6 * abs(z - root) ** 2 + .5) for root in roots] for z in points], dtype=np.int64)


def fit_counts(matrix):
    matrix = np.asarray(matrix, dtype=np.int64)
    n = len(matrix)
    operator = (matrix.astype(float) + 1.0 / n) / (matrix.sum(axis=1)[:, None] + 1.0)
    eigenvalues, eigenvectors = np.linalg.eig(operator)
    constant = min(range(n), key=lambda k: (abs(eigenvalues[k] - 1), k))
    records = []
    for k in range(n):
        vector, value = eigenvectors[:, k], eigenvalues[k]
        record = {'index': k, 'eigenvalue': [float(value.real), float(value.imag)],
                  'vector': [[float(v.real), float(v.imag)] for v in vector]}
        if k == constant:
            record['status'] = 'DISCARDED_CONSTANT_PAIR'
        elif min(map(abs, vector)) < 1e-12:
            record['status'] = 'SKIPPED_ZERO_COMPONENT'
        else:
            points = [complex(v) / abs(v) for v in vector]
            anchor = points[0].conjugate()
            points = [z * anchor for z in points]
            costs = cost_matrix(points[1:], n, range(1, n))
            rows, columns = linear_sum_assignment(costs)
            assert list(rows) == list(range(n - 1))
            positions = [0] + [int(c) + 1 for c in columns]
            q = canon(positions, n)
            record.update({'status': 'CANDIDATE_KEY', 'assignment': list(map(int, columns)),
                           'assignment_cost': sum(int(costs[i, c]) for i, c in enumerate(columns)),
                           'cost_sha256': digest(costs.tolist()), 'q': q, 'profile': profile(matrix, q)})
        records.append(record)
    candidates = [x for x in records if x['status'] == 'CANDIDATE_KEY']
    selected = min(candidates, key=lambda x: (-int(x['profile']['product']), tuple(x['q']), x['index'])) if candidates else None
    return {'status': 'FINISHED_SPECTRAL_CANDIDATES' if selected else 'UNKNOWN_NO_USABLE_EIGENVECTOR',
            'n': n, 'counts': matrix.tolist(), 'constant_index': constant, 'records': records,
            'assignment_calls': len(candidates), 'eigensystem_calls': 1,
            'selected_index': selected['index'] if selected else None}


def fit(raw, n=83):
    prefix = {name: row[:2 * len(row) // 3] for name, row in raw.items()}
    coverage = len({x for row in prefix.values() for x in row})
    if coverage != n:
        return {'status': 'UNKNOWN_COVERAGE', 'prefix_raw_coverage': coverage, 'assignment_calls': 0, 'eigensystem_calls': 0}
    return fit_counts(counts(prefix, n))
