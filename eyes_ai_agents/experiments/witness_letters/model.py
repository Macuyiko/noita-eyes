"""N34 frozen mechanical decoder and bijective letter-map search only."""
import hashlib
import math
import random
import time
from collections import Counter

import numpy as np
from numba import njit


def decode(raw, deck, operations):
    n = len(deck)
    assert sorted(deck) == list(range(n))
    assert all(sorted(op) == list(range(n)) for op in operations)
    heads = {op[0]: i for i, op in enumerate(operations)}
    assert len(heads) == len(operations)
    result = {}
    for name, row in raw.items():
        state, symbols = list(deck), []
        for t, c in enumerate(row):
            at = state.index(c)
            if at not in heads:
                raise ValueError((name, t, 'UNAVAILABLE_OPERATION'))
            s = heads[at]
            state = [state[j] for j in operations[s]]
            assert state[0] == c
            symbols.append(s)
        result[name] = symbols
    return result


def replay(symbols, deck, operations):
    result = {}
    for name, row in symbols.items():
        state = list(deck)
        output = []
        for s in row:
            state = [state[j] for j in operations[s]]
            output.append(state[0])
        result[name] = output
    return result


def split(raw):
    return ({name: row[:2 * len(row) // 3] for name, row in raw.items()},
            {name: row[2 * len(row) // 3:] for name, row in raw.items()})


def layout(raw, p):
    counts = np.bincount([s for row in raw.values() for s in row], minlength=26)
    grams = Counter(tuple(row[i:i + 4]) for row in raw.values() for i in range(len(row) - 3))
    labels = sorted(grams)
    data = np.array(labels, dtype=np.int64).reshape(-1, 4)
    weights = np.array([grams[g] for g in labels], dtype=np.int64)
    lists = [[j for j, g in enumerate(labels) if c in g] for c in range(26)]
    affected = np.full((26, max(map(len, lists), default=0)), -1, dtype=np.int64)
    sizes = np.array(list(map(len, lists)), dtype=np.int64)
    for c, entries in enumerate(lists):
        affected[c, :len(entries)] = entries
    mono = np.zeros((26, 26), dtype=np.float64)
    length = int(counts.sum())
    for c, count in enumerate(counts):
        if count:
            mono[c, :] = count * (np.log(p) - math.log(count / length))
    return data, weights, counts, affected, sizes, mono


@njit
def gram_score(gram, mapping, scores):
    a, b, c, d = [mapping[g] for g in gram]
    return scores[((a * 26 + b) * 26 + c) * 26 + d]


@njit
def kernel(start, grams, weights, affected, sizes, mono, scores, first, second, uniforms):
    key = start.copy()
    cache = np.empty(len(grams), dtype=np.float64)
    for i in range(len(grams)):
        cache[i] = gram_score(grams[i], key, scores) * weights[i]
    current = cache.sum()
    for c in range(26):
        current += mono[c, key[c]]
    best, best_key = current, key.copy()
    accepted = count = 0
    marked = np.full(len(grams), -1, dtype=np.int64)
    indices = np.empty(len(grams), dtype=np.int64)
    changed = np.empty(len(grams), dtype=np.float64)
    for j in range(len(first)):
        a, b = first[j], second[j]
        used = 0
        for c in (a, b):
            for k in range(sizes[c]):
                at = affected[c, k]
                if marked[at] != j:
                    marked[at] = j
                    indices[used] = at
                    used += 1
        delta = mono[a, key[b]] + mono[b, key[a]] - mono[a, key[a]] - mono[b, key[b]]
        key[a], key[b] = key[b], key[a]
        for k in range(used):
            at = indices[k]
            changed[k] = gram_score(grams[at], key, scores) * weights[at]
            delta += changed[k] - cache[at]
        temperature = 15. * ((.5 / 15.) ** (j / max(1, len(first) - 1)))
        count += 1
        if delta >= 0 or uniforms[j] < np.exp(delta / temperature):
            accepted += 1
            current += delta
            for k in range(used):
                cache[indices[k]] = changed[k]
            if current > best:
                best, best_key = current, key.copy()
        else:
            key[a], key[b] = key[b], key[a]
    return best_key, best, accepted, count, key, current


def schedule(seed, count):
    rng = np.random.RandomState(seed)
    first = rng.randint(26, size=count).astype(np.int64)
    second = (first + rng.randint(1, 26, size=count)) % 26
    uniforms = rng.random_sample(count)
    return first, second, uniforms


def starting(counts, p, seed, restart):
    labels = sorted(range(26), key=lambda c: (-int(counts[c]), c))
    letters = sorted(range(26), key=lambda c: (-float(p[c]), c))
    key = [0] * 26
    for c, letter in zip(labels, letters):
        key[c] = letter
    if restart:
        rng = random.Random(seed)
        for _ in range(12):
            a, b = rng.sample(range(26), 2)
            key[a], key[b] = key[b], key[a]
    return key


def fit(raw, language, seed, restarts=8, proposals=250000):
    training, _ = split(raw)
    grams, weights, counts, affected, sizes, mono = layout(training, language['unigrams'])
    started = time.monotonic()
    records = []
    for r in range(restarts):
        elapsed = time.monotonic() - started
        if elapsed >= 600:
            return {'status': 'UNKNOWN_TIMEOUT', 'restarts': records, 'wall_seconds': elapsed,
                    'seed': seed, 'restart_limit': restarts, 'proposal_limit_per_restart': proposals,
                    'safety_seconds_before_restart': 600}
        rs = seed + 1000 * r
        start = starting(counts, language['unigrams'], rs, r)
        a, b, u = schedule(rs, proposals)
        best, value, accepted, used, final, final_value = kernel(np.array(start), grams, weights, affected, sizes,
                                                               mono, language['quad_scores'], a, b, u)
        records.append({'index': r, 'seed': rs, 'start_mapping': start, 'mapping': best.tolist(),
                        'training_score': float(value), 'accepted': accepted, 'proposals': used,
                        'final_mapping': final.tolist(), 'final_training_score': float(final_value),
                        'started_seconds': elapsed,
                        'schedule_sha256': hashlib.sha256(a.astype('<i8').tobytes() + b.astype('<i8').tobytes()
                                                          + u.astype('<f8').tobytes()).hexdigest()})
    selected = max(range(len(records)), key=lambda i: records[i]['training_score'])
    return {'status': 'HEURISTIC_CANDIDATE', 'seed': seed, 'restart_limit': restarts,
            'proposal_limit_per_restart': proposals, 'safety_seconds_before_restart': 600,
            'restarts': records, 'selected_restart': selected, 'mapping': records[selected]['mapping'],
            'proposals': sum(r['proposals'] for r in records), 'wall_seconds': time.monotonic() - started}
