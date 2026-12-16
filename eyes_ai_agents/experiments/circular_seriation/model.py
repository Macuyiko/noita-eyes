"""N32 circular geometry and explicitly bounded swap search; no SAT dependency."""
import hashlib
import random
import time

import numpy as np
from numba import njit


def normalize(q):
    n = len(q)
    result = [(int(x) - int(q[0])) % n for x in q]
    if result[1] > n // 2:
        result = [-x % n for x in result]
    return result


def columns(raw):
    return [sorted({row[i] for row in raw.values() if i < len(row)})
            for i in range(max(map(len, raw.values())))]


def arrays(cols, n):
    data = np.full((len(cols), max(map(len, cols))), -1, dtype=np.int64)
    sizes = np.array(list(map(len, cols)), dtype=np.int64)
    for i, row in enumerate(cols):
        data[i, :len(row)] = row
    incident = np.zeros((n, len(cols)), dtype=np.bool_)
    for i, row in enumerate(cols):
        for c in row:
            incident[c, i] = True
    return data, sizes, incident


@njit
def column_cost(q, data, sizes, index, cap):
    n = len(q)
    points = np.sort(q[data[index, :sizes[index]]])
    gap = n + points[0] - points[-1]
    for j in range(1, len(points)):
        gap = max(gap, points[j] - points[j - 1])
    excess = max(0, n - gap + 1 - cap)
    return excess * excess


@njit
def all_costs(q, data, sizes, cap):
    return np.array([column_cost(q, data, sizes, i, cap) for i in range(len(data))])


def spectral(raw, n):
    weights = np.full((n, n), .01)
    for row in columns(raw):
        for a in row:
            for b in row:
                if a != b:
                    weights[a, b] += 1.
    degree = weights.sum(axis=1)
    matrix = weights / np.sqrt(degree[:, None] * degree[None, :])
    values, vectors = np.linalg.eigh(matrix)
    x, y = vectors[:, -2], vectors[:, -3]
    angles = np.arctan2(y, x)
    order = sorted(range(n), key=lambda c: (float(angles[c]), c))
    return {'q': normalize([order.index(c) for c in range(n)]),
            'eigenvalues': values.tolist(), 'vectors': [x.tolist(), y.tolist()],
            'matrix_sha256': hashlib.sha256(matrix.astype('<f8').tobytes()).hexdigest()}


def initial(q, seed, restart):
    result = list(q)
    if restart:
        rng = random.Random(seed)
        n = len(q)
        for _ in range(16):
            a = rng.randrange(n)
            b = (a + rng.choice((-1, 1))) % n
            ca, cb = result.index(a), result.index(b)
            result[ca], result[cb] = result[cb], result[ca]
    return result


def schedule(n, count, seed):
    # All proposal inputs are bounded arrays generated before entering the kernel.
    # NumPy RandomState (MT19937) is explicit, independent of Numba's RNG state.
    rng = np.random.RandomState(seed)
    adjacent = rng.random_sample(count) < .85
    a = rng.randint(n, size=count).astype(np.int64)
    directions = np.where(rng.randint(2, size=count) == 0, -1, 1)
    offsets = rng.randint(1, n, size=count)
    b = (a + np.where(adjacent, directions, offsets)) % n
    u = rng.random_sample(count)
    return a, b, u


@njit
def kernel(start, data, sizes, incident, cap, a, b, uniforms):
    q = start.copy()
    n = len(q)
    inverse = np.empty(n, dtype=np.int64)
    for c in range(n):
        inverse[q[c]] = c
    costs = all_costs(q, data, sizes, cap)
    cost = int(costs.sum())
    best, best_cost = q.copy(), cost
    proposed = accepted = best_at = 0
    if cost == 0:
        return best, best_cost, proposed, accepted, best_at, q, cost
    new_costs = costs.copy()
    for j in range(len(a)):
        ca, cb = inverse[a[j]], inverse[b[j]]
        q[ca], q[cb] = q[cb], q[ca]
        delta = 0
        for i in range(len(data)):
            if incident[ca, i] or incident[cb, i]:
                new_costs[i] = column_cost(q, data, sizes, i, cap)
                delta += new_costs[i] - costs[i]
        temperature = 10. * (.001 ** (j / max(1, len(a) - 1)))
        proposed += 1
        if delta <= 0 or uniforms[j] < np.exp(-delta / temperature):
            accepted += 1
            inverse[a[j]], inverse[b[j]] = cb, ca
            cost += delta
            for i in range(len(data)):
                if incident[ca, i] or incident[cb, i]:
                    costs[i] = new_costs[i]
            if cost < best_cost:
                best, best_cost, best_at = q.copy(), cost, proposed
            if cost == 0:
                break
        else:
            q[ca], q[cb] = q[cb], q[ca]
    return best, best_cost, proposed, accepted, best_at, q, cost


def phase_centers(raw, q, cap):
    n = len(q)
    result = []
    for row in columns(raw):
        allowed = [k for k in range(n) if all((q[c] + k) % n < cap for c in row)]
        assert allowed, 'Nonzero-cost key is not a witness'
        invalid = set(range(n)) - set(allowed)
        distance = lambda k: min(min((k - x) % n, (x - k) % n) for x in invalid) if invalid else n
        result.append(max(allowed, key=lambda k: (distance(k), -k)))
    return result


def fit(raw, n, cap, seed, restarts=8, proposals=50000, seconds=120):
    data, sizes, incident = arrays(columns(raw), n)
    # Compile on this training data before the safety clock; no proposal is fitted.
    all_costs(np.arange(n, dtype=np.int64), data, sizes, cap)
    preference = spectral(raw, n)
    started = time.monotonic()
    records = []
    best_q, best_cost = None, None
    for r in range(restarts):
        elapsed = time.monotonic() - started
        if elapsed >= seconds:
            break
        restart_seed = seed + 1000 * r
        start = initial(preference['q'], restart_seed, r)
        a, b, u = schedule(n, proposals, restart_seed)
        values = kernel(np.array(start, dtype=np.int64), data, sizes, incident, cap, a, b, u)
        key, cost, count, accepted, best_at, final_q, final_cost = values
        normalized = normalize(key)
        records.append({'index': r, 'seed': restart_seed, 'started_seconds': elapsed,
                        'start_q': start, 'start_cost': int(all_costs(np.array(start), data, sizes, cap).sum()),
                        'best_q': normalized, 'best_cost': int(cost), 'proposals': count,
                        'accepted': accepted, 'best_at': best_at, 'final_q': normalize(final_q),
                        'final_cost': int(final_cost),
                        'schedule_sha256': hashlib.sha256(a.astype('<i8').tobytes() + b.astype('<i8').tobytes()
                                                          + u.astype('<f8').tobytes()).hexdigest()})
        if best_cost is None or cost < best_cost:
            best_q, best_cost = normalized, int(cost)
        if cost == 0:
            break
    result = {'status': 'COMPATIBLE' if best_cost == 0 else 'UNKNOWN', 'hint': preference,
              'seed': seed, 'restart_limit': restarts, 'proposal_limit_per_restart': proposals,
              'safety_seconds_before_restart': seconds, 'restarts': records,
              'proposals': sum(x['proposals'] for x in records), 'best_cost': best_cost,
              'wall_seconds': time.monotonic() - started, 'best_q': best_q}
    if best_cost == 0:
        result['q'] = best_q
        result['keystream'] = phase_centers(raw, best_q, cap)
    return result
