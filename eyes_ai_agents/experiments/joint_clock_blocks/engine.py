"""N70 blind joint block optimizer. No synthetic truth or source access."""
import hashlib
import random
import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment


@njit(cache=False)
def distance(z, n):
    k = z % n
    return min(k, n - k) ** 2


@njit(cache=False)
def indices(x, lengths, a):
    ids = np.zeros_like(x)
    for r in range(len(lengths)):
        k = 0
        for t in range(lengths[r]):
            k = (k * a + x[r, t]) % (a ** 4)
            ids[r, t] = k
    return ids


@njit(cache=False)
def lm_score(ids, lengths, logp, offsets):
    total = 0.0
    for r in range(len(lengths)):
        for t in range(lengths[r]):
            total += logp[offsets[min(t, 3)] + ids[r, t]]
    return total


@njit(cache=False)
def lm_weights(x, ids, groups, lengths, t, logp, offsets, a):
    k = int(groups[:, t].max()) + 1
    out = np.zeros((k, a))
    for r in range(len(lengths)):
        if t >= lengths[r]:
            continue
        for p in range(a):
            factor = 1
            for j in range(t, min(t + 4, lengths[r])):
                key = ids[r, j] + (p - x[r, t]) * factor
                out[groups[r, t], p] += logp[offsets[min(j, 3)] + key]
                factor *= a
    return out


@njit(cache=False)
def apply(x, ids, groups, lengths, t, letters, a):
    for r in range(len(lengths)):
        if t >= lengths[r]:
            continue
        p = letters[groups[r, t]]
        factor = 1
        for j in range(t, min(t + 4, lengths[r])):
            ids[r, j] += (p - x[r, t]) * factor
            factor *= a
        x[r, t] = p


@njit(cache=False)
def q_cost(raw, x, lengths, s, K, n):
    out = np.zeros((n, n), dtype=np.int64)
    for r in range(len(lengths)):
        for t in range(lengths[r]):
            c, p = raw[r, t], x[r, t]
            for j in range(n):
                out[c, j] += distance(j + K[t] - s[p], n)
    return out


@njit(cache=False)
def s_cost(raw, x, lengths, q, K, n, a, cap):
    out = np.zeros((a, cap), dtype=np.int64)
    for r in range(len(lengths)):
        for t in range(lengths[r]):
            c, p = raw[r, t], x[r, t]
            for j in range(cap):
                out[p, j] += distance(q[c] + K[t] - j, n)
    return out


@njit(cache=False)
def phase_cost(raw, x, lengths, q, s, t, n):
    out = np.zeros(n, dtype=np.int64)
    for r in range(len(lengths)):
        if t < lengths[r]:
            for k in range(n):
                out[k] += distance(q[raw[r, t]] + k - s[x[r, t]], n)
    return out


@njit(cache=False)
def letter_cost(raw, groups, lengths, q, s, K, t, n, a):
    out = np.zeros((int(groups[:, t].max()) + 1, a), dtype=np.int64)
    for r in range(len(lengths)):
        if t < lengths[r]:
            for p in range(a):
                out[groups[r, t], p] += distance(q[raw[r, t]] + K[t] - s[p], n)
    return out


@njit(cache=False)
def components(raw, x, lengths, q, s, K, n):
    D, errors = 0, 0
    for r in range(len(lengths)):
        for t in range(lengths[r]):
            d = distance(q[raw[r, t]] + K[t] - s[x[r, t]], n)
            D += d
            errors += int(d != 0)
    return D, errors


def classes(raw, lengths):
    out = np.full(raw.shape, -1, dtype=np.int64)
    for t in range(raw.shape[1]):
        seen = {}
        for r, length in enumerate(lengths):
            if t < length:
                c = int(raw[r, t])
                seen.setdefault(c, len(seen))
                out[r, t] = seen[c]
    return out


def initial(raw, groups, lengths, n, a, cap, seed):
    rng = random.Random(int(seed))
    q = np.array(rng.sample(range(n), n), dtype=np.int64)
    s = np.array(rng.sample(range(cap), a), dtype=np.int64)
    K = np.array([rng.randrange(n) for _ in range(raw.shape[1])], dtype=np.int64)
    x = np.full(raw.shape, -1, dtype=np.int64)
    for t in range(raw.shape[1]):
        letters = rng.sample(range(a), int(groups[:, t].max()) + 1)
        for r, length in enumerate(lengths):
            if t < length:
                x[r, t] = letters[groups[r, t]]
    return x, q, s, K


def snapshot(raw, x, lengths, q, s, K, n, logp, offsets, a):
    value = float(lm_score(indices(x, lengths, a), lengths, logp, offsets))
    D, errors = components(raw, x, lengths, q, s, K, n)
    return {'P': x.tolist(), 'q': q.tolist(), 's': s.tolist(), 'K': K.tolist(),
            'LM': value, 'D': int(D), 'mismatches': int(errors), 'fixed_score': value - 2 * int(D)}


def fit(raw, lengths, logp, offsets, n, a, cap, start_seeds, fit_seeds, sweeps):
    assert 1 <= a <= cap <= n and sweeps >= 2 and len(start_seeds) == len(fit_seeds) > 0
    assert np.all(lengths > 0) and raw.shape[1] == int(max(lengths))
    groups = classes(raw, lengths)
    assert all(int(groups[:, t].max()) < a for t in range(raw.shape[1]))
    restarts = []
    for restart, (start_seed, fit_seed) in enumerate(zip(start_seeds, fit_seeds)):
        x, q, s, K = initial(raw, groups, lengths, n, a, cap, start_seed)
        first = snapshot(raw, x, lengths, q, s, K, n, logp, offsets, a)
        ids = indices(x, lengths, a)
        rng = np.random.RandomState(int(fit_seed))
        schedule = hashlib.sha256()
        history, best, best_sweep = [], None, None
        def noise(shape):
            u = rng.random_sample(shape)
            schedule.update(np.asarray(u, dtype='<f8').tobytes())
            return -np.log(-np.log(np.clip(u, 1e-12, 1 - 1e-12)))
        for sweep in range(sweeps):
            weight = .001 * (2 / .001) ** (sweep / (sweeps - 1))
            temperature = 4 * (.01 / 4) ** (sweep / (sweeps - 1))
            _, q = linear_sum_assignment(weight * q_cost(raw, x, lengths, s, K, n) - temperature * noise((n, n)))
            _, s = linear_sum_assignment(weight * s_cost(raw, x, lengths, q, K, n, a, cap) - temperature * noise((a, cap)))
            order = rng.permutation(raw.shape[1])
            schedule.update(np.asarray(order, dtype='<i8').tobytes())
            for t0 in order:
                t = int(t0)
                K[t] = int(np.argmin(weight * phase_cost(raw, x, lengths, q, s, t, n) - temperature * noise((n,))))
                w = lm_weights(x, ids, groups, lengths, t, logp, offsets, a) - weight * letter_cost(raw, groups, lengths, q, s, K, t, n, a)
                _, letters = linear_sum_assignment(-(w + temperature * noise(w.shape)))
                apply(x, ids, groups, lengths, t, letters, a)
                K[t] = int(np.argmin(weight * phase_cost(raw, x, lengths, q, s, t, n) - temperature * noise((n,))))
            rebuilt = indices(x, lengths, a)
            assert np.array_equal(ids, rebuilt), 'ngram cache defect'
            state = snapshot(raw, x, lengths, q, s, K, n, logp, offsets, a)
            history.append({k: state[k] for k in ('LM', 'D', 'mismatches', 'fixed_score')})
            if best is None or state['fixed_score'] > best['fixed_score']:
                best, best_sweep = state, sweep
        restarts.append({'restart': restart, 'start_seed': int(start_seed), 'fit_seed': int(fit_seed),
                         'initial': first, 'best': best, 'best_sweep': best_sweep, 'final': state,
                         'history': history, 'schedule_sha256': schedule.hexdigest(),
                         'assignment_calls': sweeps * (raw.shape[1] + 2), 'phase_enumerations': sweeps * raw.shape[1] * 2})
    selected = min(range(len(restarts)), key=lambda r: (-restarts[r]['best']['fixed_score'], r))
    return {'status': 'FINISHED_BLIND_JOINT_SOFT_CLOCK_SEARCH_NOT_SOLUTION', 'n': n, 'alphabet': a, 'cap': cap,
            'sweeps': sweeps, 'restarts': restarts, 'selected_restart': selected,
            'assignment_calls': sum(r['assignment_calls'] for r in restarts),
            'phase_enumerations': sum(r['phase_enumerations'] for r in restarts)}
