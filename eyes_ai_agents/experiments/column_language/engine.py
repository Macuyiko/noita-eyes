"""N68 full-ciphertext equality-grid optimizer. No raw labels, source or keys."""
import hashlib
import math
import random
import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment


@njit(cache=False)
def indices(x, lengths, alphabet):
    result = np.zeros_like(x)
    modulus = alphabet ** 4
    for r in range(x.shape[0]):
        value = 0
        for t in range(lengths[r]):
            value = (value * alphabet + x[r, t]) % modulus
            result[r, t] = value
    return result


@njit(cache=False)
def score_ids(ids, lengths, logp, offsets):
    score = 0.0
    for r in range(ids.shape[0]):
        for t in range(lengths[r]):
            score += logp[offsets[min(t, 3)] + ids[r, t]]
    return score


@njit(cache=False)
def weights(x, ids, groups, lengths, t, logp, offsets, alphabet):
    k = 0
    for r in range(x.shape[0]):
        k = max(k, groups[r, t] + 1)
    result = np.zeros((k, alphabet), dtype=np.float64)
    for r in range(x.shape[0]):
        if t >= lengths[r]:
            continue
        g, old = groups[r, t], x[r, t]
        for c in range(alphabet):
            factor = 1
            for j in range(t, min(t + 4, lengths[r])):
                key = ids[r, j] + (c - old) * factor
                result[g, c] += logp[offsets[min(j, 3)] + key]
                factor *= alphabet
    return result


@njit(cache=False)
def apply(x, ids, groups, lengths, t, letters, alphabet):
    changed = False
    for r in range(x.shape[0]):
        if t >= lengths[r]:
            continue
        c = letters[groups[r, t]]
        delta, factor = c - x[r, t], 1
        if delta:
            changed = True
        for j in range(t, min(t + 4, lengths[r])):
            ids[r, j] += delta * factor
            factor *= alphabet
        x[r, t] = c
    return changed


def initial(groups, lengths, alphabet, seed):
    rng = random.Random(int(seed))
    x = np.full(groups.shape, -1, dtype=np.int64)
    for t in range(groups.shape[1]):
        k = int(groups[:, t].max()) + 1
        letters = rng.sample(range(alphabet), k)
        for r in range(groups.shape[0]):
            if t < lengths[r]:
                x[r, t] = letters[groups[r, t]]
    return x


def fit(groups, lengths, logp, offsets, alphabet, start_seeds, fit_seeds, sweeps=100):
    assert np.all(lengths > 0) and groups.shape[1] == int(max(lengths)) and sweeps >= 2
    assert len(start_seeds) == len(fit_seeds)
    restarts, total = [], 0
    for r, (start_seed, fit_seed) in enumerate(zip(start_seeds, fit_seeds)):
        x = initial(groups, lengths, alphabet, start_seed)
        ids = indices(x, lengths, alphabet)
        first = x.copy()
        initial_score = score_ids(ids, lengths, logp, offsets)
        rng = np.random.RandomState(int(fit_seed))
        schedule, history, best, best_score, best_sweep = hashlib.sha256(), [], None, -math.inf, None
        changes, calls = 0, 0
        for sweep in range(sweeps):
            temperature = 4.0 * (.01 / 4.0) ** (sweep / (sweeps - 1))
            order = rng.permutation(groups.shape[1])
            schedule.update(np.asarray(order, dtype='<i8').tobytes())
            for t in order:
                potential = weights(x, ids, groups, lengths, int(t), logp, offsets, alphabet)
                uniforms = rng.random_sample(potential.shape)
                schedule.update(np.asarray(uniforms, dtype='<f8').tobytes())
                noise = -np.log(-np.log(np.clip(uniforms, 1e-12, 1 - 1e-12)))
                rows, letters = linear_sum_assignment(-(potential + temperature * noise))
                assert np.array_equal(rows, np.arange(len(potential)))
                changes += int(apply(x, ids, groups, lengths, int(t), letters, alphabet))
                calls += 1
            rebuilt = indices(x, lengths, alphabet)
            assert np.array_equal(ids, rebuilt), 'Ngram index cache defect'
            value = float(score_ids(rebuilt, lengths, logp, offsets))
            history.append(value)
            if value > best_score:
                best_score, best_sweep, best = value, sweep, x.copy()
        total += calls
        restarts.append({'restart': r, 'start_seed': int(start_seed), 'fit_seed': int(fit_seed),
                         'initial': first.tolist(), 'initial_score': float(initial_score),
                         'best': best.tolist(), 'best_score': best_score, 'best_sweep': best_sweep,
                         'final': x.tolist(), 'final_score': history[-1], 'sweep_scores': history,
                         'assignment_calls': calls, 'changed_columns': changes,
                         'schedule_sha256': schedule.hexdigest()})
    selected = min(range(len(restarts)), key=lambda r: (-restarts[r]['best_score'], r))
    return {'status': 'FINISHED_TRANSDUCTIVE_EQUALITY_GRID_SEARCH_NOT_KEY_RECOVERY',
            'evaluation_mode': 'FULL_CIPHERTEXT_TRANSDUCTIVE_NOT_PREDICTION',
            'alphabet': alphabet, 'sweeps_per_restart': sweeps, 'restarts': restarts,
            'assignment_calls': total, 'selected_restart': selected}
