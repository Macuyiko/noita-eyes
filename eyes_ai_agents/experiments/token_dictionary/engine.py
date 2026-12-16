"""N58 normalized no-repeat token language and raw->token permutation search."""
import hashlib
import itertools
import json
import random
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N58|2026102958|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def model():
    from experiments.posterior_deck.engine import model as language
    from experiments.collapsed_rank.engine import normalize
    probabilities, logs, language_hash = language()
    values, normalized_hash = normalize(ROOT / 'experiments/homophonic_language/resources/en.txt')
    train = values[:7 * len(values) // 10].tolist()
    counts = Counter(zip(train, train[1:]))
    others = sorted(((a, b) for a in range(26) for b in range(26) if a != b),
                    key=lambda p: (-counts[p], p))[:31]
    strings = [(l,) for l in range(26)] + [(l, l) for l in range(26)] + others
    tokens = np.full((83, 2), -1, dtype=np.int64)
    lengths = np.array(list(map(len, strings)), dtype=np.int64)
    for i, token in enumerate(strings):
        tokens[i, :len(token)] = token
    mass, logmass, lognorm = tables(logs, tokens, lengths)
    h = hashlib.sha256(tokens.astype('<i8').tobytes() + lengths.astype('<i8').tobytes()
                       + mass.astype('<f8').tobytes() + lognorm.astype('<f8').tobytes()).hexdigest()
    return {'probabilities': probabilities, 'logs': logs, 'tokens': tokens, 'lengths': lengths,
            'mass': mass, 'logmass': logmass, 'lognorm': lognorm, 'sha256': h,
            'language_sha256': language_hash, 'normalized_sha256': normalized_hash,
            'strings': [''.join(chr(97 + c) for c in token) for token in strings]}


@njit
def tables(logs, tokens, lengths):
    a, n = len(logs[0]), len(tokens)
    offsets = np.array([0, 1, 1 + a, 1 + a + a * a])
    states = 1 + a + a * a + a ** 3
    logmass = np.empty((states, n))
    for state in range(states):
        order = 3 if state >= offsets[3] else (2 if state >= offsets[2] else (1 if state else 0))
        code = state - offsets[order]
        for token in range(n):
            k, context, value = order, code, 0.0
            for j in range(lengths[token]):
                l = tokens[token, j]
                value += logs[k][context * a + l]
                context = (context % (a * a)) * a + l
                k = min(3, k + 1)
            logmass[state, token] = value
    mass = np.exp(logmass)
    lognorm = np.empty((states, n + 1))
    for state in range(states):
        total = np.sum(mass[state])
        for previous in range(n):
            lognorm[state, previous] = np.log(total - mass[state, previous])
        lognorm[state, n] = np.log(total)
    return mass, logmass, lognorm


@njit
def position_score(raw, position, begin, key, tokens, lengths, logmass, lognorm, a):
    context, order = 0, 0
    for i in range(max(begin, position - 3), position):
        token = key[raw[i]]
        for j in range(lengths[token]):
            context = (context % (a * a)) * a + tokens[token, j]
            order = min(3, order + 1)
    offset = 0 if order == 0 else (1 if order == 1 else (1 + a if order == 2 else 1 + a + a * a))
    state = offset + context
    previous = key[raw[position - 1]] if position > begin else len(key)
    token = key[raw[position]]
    if previous == token:
        return -np.inf
    return logmass[state, token] - lognorm[state, previous]


def layout(rows, n=83):
    raw = np.array(sum(rows, []), dtype=np.int64)
    begins, ends, at = [], [], 0
    for row in rows:
        begins += [at] * len(row)
        ends += [at + len(row)] * len(row)
        at += len(row)
    members = np.full((n, len(raw)), -1, dtype=np.int64)
    counts = np.zeros(n, dtype=np.int64)
    for t, c in enumerate(raw):
        members[c, counts[c]] = t
        counts[c] += 1
    return raw, np.array(begins), np.array(ends), members, counts


@njit
def all_scores(raw, begins, key, tokens, lengths, logmass, lognorm, a):
    scores = np.empty(len(raw))
    for t in range(len(raw)):
        scores[t] = position_score(raw, t, begins[t], key, tokens, lengths, logmass, lognorm, a)
    return scores


@njit
def trial(raw, begins, ends, members, counts, key, left, right, scores,
          tokens, lengths, logmass, lognorm, a, marks, stamp, touched, values):
    key[left], key[right] = key[right], key[left]
    used = 0
    for c in (left, right):
        for item in range(counts[c]):
            t = members[c, item]
            for position in range(t, min(t + 4, ends[t])):
                if marks[position] != stamp:
                    marks[position] = stamp
                    touched[used] = position
                    used += 1
    delta = 0.0
    for i in range(used):
        t = touched[i]
        value = position_score(raw, t, begins[t], key, tokens, lengths, logmass, lognorm, a)
        values[i] = value
        delta += value - scores[t]
    return delta, used


@njit
def search(raw, begins, ends, members, counts, tokens, lengths, logmass, lognorm, number, steps, a=26):
    np.random.seed(number)
    n = len(tokens)
    key = np.random.permutation(n)
    scores = all_scores(raw, begins, key, tokens, lengths, logmass, lognorm, a)
    current = np.sum(scores)
    best, bestkey = current, key.copy()
    marks = np.zeros(len(raw), dtype=np.int64)
    touched = np.empty(len(raw), dtype=np.int64)
    values = np.empty(len(raw))
    accepted = 0
    trace = np.zeros(((steps + 24999) // 25000, 4))
    for step in range(steps):
        left = np.random.randint(n)
        right = np.random.randint(n - 1)
        if right >= left:
            right += 1
        delta, used = trial(raw, begins, ends, members, counts, key, left, right, scores,
                            tokens, lengths, logmass, lognorm, a, marks, step + 1, touched, values)
        temperature = 15 * np.exp(np.log(.5 / 15) * step / max(1, steps - 1))
        if delta >= 0 or np.log(np.random.random()) < delta / temperature:
            accepted += 1
            current += delta
            for i in range(used):
                scores[touched[i]] = values[i]
            if current > best:
                best, bestkey = current, key.copy()
        else:
            key[left], key[right] = key[right], key[left]
        if (step + 1) % 25000 == 0 or step + 1 == steps:
            trace[step // 25000] = np.array([float(step + 1), current, best, float(accepted)])
    return best, bestkey, current, key, accepted, trace


def encode_source(letters, model):
    lookup = {tuple(model['tokens'][i, :n]): i for i, n in enumerate(model['lengths'])}
    def choices(pos, prev):
        return [(lookup[tuple(letters[pos:pos + size])], size) for size in (2, 1)
                if pos + size <= len(letters) and tuple(letters[pos:pos + size]) in lookup
                and lookup[tuple(letters[pos:pos + size])] != prev]
    @lru_cache(None)
    def possible(pos, prev):
        return pos == len(letters) or any(possible(pos + size, token) for token, size in choices(pos, prev))
    if not possible(0, -1):
        return None
    result, at, prev = [], 0, -1
    while at < len(letters):
        token, size = next((token, size) for token, size in choices(at, prev) if possible(at + size, token))
        result.append(token)
        at += size
        prev = token
    return result


def fixtures(m):
    from experiments.collapsed_rank.engine import normalize
    path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    source, _ = normalize(path)
    plants = []
    for i in range(4):
        rng = random.Random(seed('plant', i))
        key = rng.sample(range(83), 83)
        inverse = [key.index(t) for t in range(83)]
        offset = rng.randrange(len(source) - 2072 + 1) if i >= 2 else None
        at = offset
        plain, raw = [], []
        for n in LENGTHS:
            if i < 2:
                text, state, prev = [], [], -1
                for _ in range(n):
                    code = 0
                    for l in state:
                        code = 26 * code + l
                    h = (0, 1, 27, 703)[len(state)] + code
                    weights = m['mass'][h].copy()
                    if prev >= 0:
                        weights[prev] = 0
                    token = rng.choices(range(83), weights=weights, k=1)[0]
                    text.append(token)
                    state = (state + m['tokens'][token, :m['lengths'][token]].tolist())[-3:]
                    prev = token
            else:
                lookahead = source[at:at + 2 * n].tolist()
                text = encode_source(lookahead, m)
                if text is None or len(text) < n:
                    plants.append({'index': i, 'status': 'UNKNOWN_INPUT'})
                    break
                text = text[:n]
                at += sum(int(m['lengths'][token]) for token in text)
            plain.append(text)
            raw.append([inverse[token] for token in text])
        else:
            plants.append({'index': i, 'status': 'AVAILABLE', 'key': key, 'key_sha256': digest(key),
                           'token_truth': plain, 'raw': raw, 'source_offset': offset})
    return plants


def controls(corpus):
    path = ROOT / 'results/conditional_gap.json'
    assert sha(path) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    pins = json.loads(path.read_text())['mask_fixed_indices']
    results = []
    for j in range(16):
        number = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{j}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng = random.Random(number)
        raw, permutations = {}, {}
        for name in NAMES:
            row = corpus[name]
            cut = 2 * len(row) // 3
            train, suffix = Counter(row[:cut]), Counter(row[cut:])
            frozen = {row[t] for t in pins[name]}
            groups = {}
            for c in range(83):
                if c not in frozen:
                    groups.setdefault((train[c], suffix[c]), []).append(c)
            p = list(range(83))
            for _, members in sorted(groups.items()):
                for c, image in zip(members, rng.sample(members, len(members))):
                    p[c] = image
            raw[name] = [p[c] for c in row]
            permutations[name] = p
        results.append({'index': j, 'raw': raw, 'permutations': permutations})
    return results
