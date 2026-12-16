"""N36 weighted-edge histogram search; no language score or plaintext input."""
import hashlib
import json
import math
import random
import time
from collections import Counter

import numpy as np
from numba import njit


def normalize(q):
    n = len(q)
    origin = int(q[0])
    scale = pow((int(q[1]) - origin) % n, -1, n)
    return [((int(x) - origin) * scale) % n for x in q]


def decode(raw, q):
    n = len(q)
    output = {}
    for name, row in raw.items():
        previous, values = 0, []
        for c in row:
            values.append((q[c] - q[previous]) % n)
            previous = c
        output[name] = values
    return output


def histogram(raw, q):
    return np.bincount([d for row in decode(raw, q).values() for d in row], minlength=len(q))


def tables(length):
    return np.array([x * math.log(x) if x else 0. for x in range(length + 1)], dtype=np.float64)


def layout(raw, n):
    edges = Counter()
    for row in raw.values():
        previous = 0
        for c in row:
            assert 0 <= c < n
            edges[previous, c] += 1
            previous = c
    pairs = sorted(edges)
    first = np.array([x for x, _ in pairs], dtype=np.int64)
    second = np.array([y for _, y in pairs], dtype=np.int64)
    weights = np.array([edges[p] for p in pairs], dtype=np.int64)
    lists = [[j for j, (x, y) in enumerate(pairs) if c in (x, y)] for c in range(n)]
    incident = np.full((n, max(map(len, lists))), -1, dtype=np.int64)
    sizes = np.array(list(map(len, lists)), dtype=np.int64)
    for c, indices in enumerate(lists):
        incident[c, :len(indices)] = indices
    return first, second, weights, incident, sizes, tables(sum(map(len, raw.values())))


def starting(n, seed):
    return [0, 1] + random.Random(seed).sample(range(2, n), n - 2)


def schedule(n, count, seed):
    rng = np.random.RandomState(seed)
    first = rng.randint(n - 2, size=count).astype(np.int64) + 2
    offsets = rng.randint(1, n - 2, size=count)
    second = 2 + ((first - 2 + offsets) % (n - 2))
    return first, second, rng.random_sample(count)


@njit
def kernel(start, edge_a, edge_b, weights, incident, sizes, terms, first, second, uniforms, trace=False):
    q = start.copy()
    n = len(q)
    codes = np.empty(len(weights), dtype=np.int64)
    counts = np.zeros(n, dtype=np.int64)
    for j in range(len(weights)):
        codes[j] = (q[edge_b[j]] - q[edge_a[j]]) % n
        counts[codes[j]] += weights[j]
    current = 0.
    for d in range(1, n):
        current += terms[counts[d]]
    best, best_q = current, q.copy()
    accepted = proposed = 0
    marked = np.full(len(weights), -1, dtype=np.int64)
    indices = np.empty(len(weights), dtype=np.int64)
    changed_codes = np.empty(len(weights), dtype=np.int64)
    change = np.zeros(n, dtype=np.int64)
    trace_q = np.empty((len(first) if trace else 0, n), dtype=np.int64)
    trace_counts = np.empty((len(first) if trace else 0, n), dtype=np.int64)
    trace_scores = np.empty(len(first) if trace else 0, dtype=np.float64)
    trace_accept = np.empty(len(first) if trace else 0, dtype=np.bool_)
    for j in range(len(first)):
        a, b = first[j], second[j]
        q[a], q[b] = q[b], q[a]
        change[:] = 0
        used = 0
        for c in (a, b):
            for k in range(sizes[c]):
                edge = incident[c, k]
                if marked[edge] != j:
                    marked[edge] = j
                    code = (q[edge_b[edge]] - q[edge_a[edge]]) % n
                    change[codes[edge]] -= weights[edge]
                    change[code] += weights[edge]
                    indices[used], changed_codes[used] = edge, code
                    used += 1
        value = 0.
        # Re-sum the cached counts in fixed bin order to avoid cumulative float drift.
        for d in range(1, n):
            value += terms[counts[d] + change[d]]
        delta = value - current
        temperature = 10. * ((.05 / 10.) ** (j / max(1, len(first) - 1)))
        take = delta >= 0 or uniforms[j] < np.exp(delta / temperature)
        proposed += 1
        if take:
            accepted += 1
            counts += change
            for k in range(used):
                codes[indices[k]] = changed_codes[k]
            current = value
            if current > best:
                best, best_q = current, q.copy()
        else:
            q[a], q[b] = q[b], q[a]
        if trace:
            trace_q[j, :] = q
            trace_counts[j, :] = counts
            trace_scores[j], trace_accept[j] = current, take
    return best_q, best, accepted, proposed, q, current, trace_q, trace_counts, trace_scores, trace_accept


def fit(raw, n, seed, restarts=8, proposals=250000):
    data = layout(raw, n)
    assert all(a != b for a, b in zip(data[0], data[1])), 'INFEASIBLE_NONZERO_INCREMENT_SELF_LOOP'
    started = time.monotonic()
    records = []
    for r in range(restarts):
        elapsed = time.monotonic() - started
        if elapsed >= 600:
            return {'status': 'UNKNOWN_TIMEOUT', 'seed': seed, 'restart_limit': restarts,
                    'proposal_limit_per_restart': proposals, 'safety_seconds_before_restart': 600,
                    'restarts': records, 'wall_seconds': elapsed}
        rs = seed + 1000 * r
        start = starting(n, rs)
        a, b, u = schedule(n, proposals, rs)
        result = kernel(np.array(start), *data, a, b, u)
        best_q, score, accepted, used, final_q, final_score = result[:6]
        records.append({'index': r, 'seed': rs, 'started_seconds': elapsed, 'start_q': start,
                        'q': best_q.tolist(), 'score': float(score), 'accepted': accepted, 'proposals': used,
                        'final_q': final_q.tolist(), 'final_score': float(final_score),
                        'schedule_sha256': hashlib.sha256(a.astype('<i8').tobytes() + b.astype('<i8').tobytes()
                                                          + u.astype('<f8').tobytes()).hexdigest()})
    selected = max(range(restarts), key=lambda r: records[r]['score'])
    return {'status': 'HEURISTIC_CANDIDATE', 'seed': seed, 'restart_limit': restarts,
            'proposal_limit_per_restart': proposals, 'safety_seconds_before_restart': 600,
            'restarts': records, 'selected_restart': selected, 'q': records[selected]['q'],
            'score': records[selected]['score'],
            'q_sha256': hashlib.sha256(json.dumps(records[selected]['q'], separators=(',', ':')).encode()).hexdigest(),
            'proposals': sum(e['proposals'] for e in records),
            'wall_seconds': time.monotonic() - started}
