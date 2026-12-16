"""N75 prefix-only 25-slot substitution fitting. No raw/tag/suffix/truth inputs."""
import math
import random
import numpy as np
from numba import njit


def layout(grid, lengths, alphabet):
    rows = [row[:int(length)].tolist() for row, length in zip(grid, lengths)]
    grams = np.array([row[t:t + 4] for row in rows for t in range(len(row) - 3)], dtype=np.int64).reshape(-1, 4)
    counts = np.bincount([c for row in rows for c in row], minlength=alphabet).astype(np.int64)
    affected = np.zeros((alphabet, len(grams)), dtype=np.int64)
    sizes = np.zeros(alphabet, dtype=np.int64)
    for c in range(alphabet):
        ids = np.flatnonzero(np.any(grams == c, axis=1))
        sizes[c] = len(ids)
        affected[c, :len(ids)] = ids
    return grams, counts, affected, sizes


def monogram_table(n, probabilities):
    table = np.zeros((len(probabilities), n + 1))
    for letter, probability in enumerate(probabilities):
        for count in range(1, n + 1):
            table[letter, count] = -count * math.log(count / (n * probability))
    return table


def initial(counts, probabilities, start_seed, frequency=False):
    a = len(probabilities)
    if not frequency:
        return np.array(random.Random(int(start_seed)).sample(range(a), a), dtype=np.int64)
    slots = sorted(range(a), key=lambda c: (-int(counts[c]), c))
    letters = sorted(range(a), key=lambda c: (-float(probabilities[c]), c))
    key = np.zeros(a, dtype=np.int64)
    for slot, letter in zip(slots, letters):
        key[slot] = letter
    return key


@njit(cache=False)
def gram_score(key, gram, quad, a):
    return quad[((key[gram[0]] * a + key[gram[1]]) * a + key[gram[2]]) * a + key[gram[3]]]


@njit(cache=False)
def score(key, grams, counts, quad, mono, a):
    value = 0.0
    for gram in grams:
        value += gram_score(key, gram, quad, a)
    for slot in range(a):
        value += mono[key[slot], counts[slot]]
    return value


@njit(cache=False)
def swap_delta(key, first, second, counts, grams, affected, sizes, quad, mono, scores, marks, stamp, touched, proposed):
    a = len(key)
    old_a, old_b = key[first], key[second]
    delta = (mono[old_b, counts[first]] + mono[old_a, counts[second]]
             - mono[old_a, counts[first]] - mono[old_b, counts[second]])
    key[first], key[second] = old_b, old_a
    length = 0
    for j in range(sizes[first]):
        i = affected[first, j]
        marks[i] = stamp
        touched[length] = i
        length += 1
    for j in range(sizes[second]):
        i = affected[second, j]
        if marks[i] != stamp:
            marks[i] = stamp
            touched[length] = i
            length += 1
    for j in range(length):
        i = touched[j]
        proposed[j] = gram_score(key, grams[i], quad, a)
        delta += proposed[j] - scores[i]
    return delta, length


@njit(cache=False)
def anneal(initial_key, grams, counts, affected, sizes, quad, mono, steps, fit_seed):
    np.random.seed(fit_seed)
    key, a = initial_key.copy(), len(initial_key)
    scores = np.array([gram_score(key, gram, quad, a) for gram in grams])
    total = score(key, grams, counts, quad, mono, a)
    best, best_key, accepted = total, key.copy(), 0
    marks = np.zeros(len(grams), dtype=np.int64)
    touched = np.empty(len(grams), dtype=np.int64)
    proposed = np.empty(len(grams))
    checkpoint_count = (steps + 999) // 1000
    checkpoint_keys = np.empty((checkpoint_count, a), dtype=np.int64)
    checkpoint_best = np.empty((checkpoint_count, a), dtype=np.int64)
    checkpoint_scores = np.empty((checkpoint_count, 4))
    checksum = np.uint64(14695981039346656037)
    prime = np.uint64(1099511628211)
    checkpoint_checksums = np.empty(checkpoint_count, dtype=np.uint64)
    best_step, check_index = 0, 0
    for step in range(steps):
        first = np.random.randint(a)
        second = np.random.randint(a - 1)
        if second >= first:
            second += 1
        uniform = np.random.random()
        checksum = (checksum ^ np.uint64(first + 1)) * prime
        checksum = (checksum ^ np.uint64(second + 1)) * prime
        checksum = (checksum ^ np.uint64(uniform * 9007199254740992.0)) * prime
        delta, length = swap_delta(key, first, second, counts, grams, affected, sizes, quad, mono,
                                  scores, marks, step + 1, touched, proposed)
        temperature = 15 * math.exp(math.log(.5 / 15) * step / max(steps - 1, 1))
        if delta >= 0 or uniform < math.exp(delta / temperature):
            accepted += 1
            for j in range(length):
                scores[touched[j]] = proposed[j]
            total += delta
            if total > best:
                best, best_key, best_step = total, key.copy(), step + 1
        else:
            key[first], key[second] = key[second], key[first]
        if (step + 1) % 1000 == 0 or step + 1 == steps:
            literal = score(key, grams, counts, quad, mono, a)
            literal_best = score(best_key, grams, counts, quad, mono, a)
            assert abs(literal - total) < 1e-6 and abs(literal_best - best) < 1e-6
            for i in range(len(grams)):
                assert abs(scores[i] - gram_score(key, grams[i], quad, a)) < 1e-10
            # Recomputed scores bound numerical cache drift, without a new search.
            total, best = literal, literal_best
            checkpoint_keys[check_index], checkpoint_best[check_index] = key, best_key
            checkpoint_scores[check_index] = np.array([step + 1, total, best, accepted])
            checkpoint_checksums[check_index] = checksum
            check_index += 1
    return key, best_key, best_step, accepted, checksum, checkpoint_keys, checkpoint_best, checkpoint_scores, checkpoint_checksums


def fit(grid, lengths, quad, probabilities, start_seeds, fit_seeds, steps):
    a = len(probabilities)
    assert a > 1 and steps > 0 and len(start_seeds) == len(fit_seeds) > 0
    assert np.all(lengths >= 4) and grid.shape[1] == int(max(lengths))
    grams, counts, affected, sizes = layout(grid, lengths, a)
    mono = monogram_table(int(sum(lengths)), probabilities)
    restarts = []
    for i, (start_seed, fit_seed) in enumerate(zip(start_seeds, fit_seeds)):
        first = initial(counts, probabilities, start_seed, frequency=i == 0)
        output = anneal(first, grams, counts, affected, sizes, quad, mono, int(steps), int(fit_seed))
        final, best, best_step, accepted, checksum, keys, best_keys, values, checksums = output
        checkpoints = [{'step': int(value[0]), 'current_key': key.tolist(), 'best_key': best_key.tolist(),
                        'current_score': float(value[1]), 'best_score': float(value[2]), 'accepted': int(value[3]),
                        'schedule_checksum64': f'{int(h):016x}'} for value, key, best_key, h in zip(values, keys, best_keys, checksums)]
        restarts.append({'restart': i, 'start_seed': int(start_seed), 'fit_seed': int(fit_seed), 'initial_key': first.tolist(),
                         'initial_score': float(score(first, grams, counts, quad, mono, a)), 'best_key': best.tolist(),
                         'best_score': float(score(best, grams, counts, quad, mono, a)), 'best_step': int(best_step),
                         'final_key': final.tolist(), 'final_score': float(score(final, grams, counts, quad, mono, a)),
                         'accepted': int(accepted), 'proposals': int(steps), 'schedule_checksum64': f'{int(checksum):016x}',
                         'checkpoints': checkpoints})
    chosen = min(range(len(restarts)), key=lambda i: (-restarts[i]['best_score'], i))
    return {'status': 'FINISHED_PREFIX_ONLY_BIJECTIVE_SUBSTITUTION_SEARCH_NOT_SOLUTION', 'alphabet_size': a,
            'selected_restart': chosen, 'key': restarts[chosen]['best_key'], 'prefix_score': restarts[chosen]['best_score'],
            'seen_slots': np.flatnonzero(counts > 0).tolist(), 'proposals': int(steps) * len(restarts), 'restarts': restarts}
