"""N99local60class kernel; extracted numerical primitives only."""
import math
import numpy as np
from numba import njit

@njit(cache=True)
def gram_score(key, gram, table, size):
    return table[((key[gram[0]] * size + key[gram[1]]) * size + key[gram[2]]) * size + key[gram[3]]]

@njit(cache=True)
def trial_delta(key, first, second, new_letter, glyph_counts, letter_counts, grams,
                affected, affected_sizes, quad, mono, size, scores, marks, stamp, touched, trial_scores):
    """Temporarily update key; caller commits counts/cache or restores the key."""
    old_letter = key[first]
    mass = glyph_counts[first]
    if second >= 0:
        mass -= glyph_counts[second]
    prior_delta = (mono[old_letter, letter_counts[old_letter] - mass]
                   + mono[new_letter, letter_counts[new_letter] + mass]
                   - mono[old_letter, letter_counts[old_letter]]
                   - mono[new_letter, letter_counts[new_letter]])
    key[first] = new_letter
    if second >= 0:
        key[second] = old_letter
    length = 0
    for item in range(affected_sizes[first]):
        index = affected[first, item]
        marks[index] = stamp
        touched[length] = index
        length += 1
    if second >= 0:
        for item in range(affected_sizes[second]):
            index = affected[second, item]
            if marks[index] != stamp:
                marks[index] = stamp
                touched[length] = index
                length += 1
    delta = prior_delta
    for item in range(length):
        index = touched[item]
        value = gram_score(key, grams[index], quad, size)
        trial_scores[item] = value
        delta += value - scores[index]
    return delta, length, mass

@njit(cache=True)
def anneal(grams, glyph_counts, affected, affected_sizes, quad, mono, probabilities, steps, seed):
    np.random.seed(seed)
    size = len(probabilities)
    cumulative = np.cumsum(probabilities)
    key = np.zeros(60, dtype=np.int64)
    letter_counts = np.zeros(size, dtype=np.int64)
    for glyph in range(60):
        key[glyph] = min(np.searchsorted(cumulative, np.random.random()), size - 1)
        letter_counts[key[glyph]] += glyph_counts[glyph]
    scores = np.empty(len(grams), dtype=np.float64)
    total = 0.0
    for index in range(len(grams)):
        scores[index] = gram_score(key, grams[index], quad, size)
        total += scores[index]
    for letter in range(size):
        total += mono[letter, letter_counts[letter]]
    best = total
    best_key = key.copy()
    touched = np.empty(len(grams), dtype=np.int64)
    trial_scores = np.empty(len(grams), dtype=np.float64)
    marks = np.zeros(len(grams), dtype=np.int64)
    accepted = 0
    for step in range(steps):
        first = np.random.randint(60)
        old_letter = key[first]
        second = -1
        if np.random.random() < 0.8:
            new_letter = np.random.randint(size)
        else:
            second = np.random.randint(60)
            new_letter = key[second]
        if new_letter == old_letter:
            continue
        delta, length, mass = trial_delta(
            key, first, second, new_letter, glyph_counts, letter_counts, grams,
            affected, affected_sizes, quad, mono, size, scores, marks, step + 1, touched, trial_scores)
        temperature = 15.0 * math.exp(math.log(0.5 / 15.0) * step / max(steps - 1, 1))
        if delta >= 0.0 or np.random.random() < math.exp(delta / temperature):
            accepted += 1
            letter_counts[old_letter] -= mass
            letter_counts[new_letter] += mass
            for item in range(length):
                scores[touched[item]] = trial_scores[item]
            total += delta
            if total > best:
                best = total
                best_key = key.copy()
        else:
            key[first] = old_letter
            if second >= 0:
                key[second] = new_letter
    return best, best_key, accepted
