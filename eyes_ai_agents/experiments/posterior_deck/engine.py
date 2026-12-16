"""N57 full common-deck likelihood and exact single-panel posterior proposals."""
import hashlib
import json
import random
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
    return int.from_bytes(hashlib.sha256(f'N57|2026102957|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def model():
    from experiments.collapsed_rank.engine import normalize
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text, normalized_hash = normalize(path)
    assert normalized_hash == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    x = text[:7 * len(text) // 10]
    p1 = (np.bincount(x, minlength=26) + .5) / (len(x) + 13)
    probabilities = [p1]
    for k in (2, 3, 4):
        codes = np.zeros(len(x) - k + 1, dtype=np.int64)
        for j in range(k):
            codes = codes * 26 + x[j:j + len(codes)]
        counts = np.bincount(codes, minlength=26 ** k).reshape((26,) * k)
        lower = probabilities[-1]
        probability = (counts + 20 * lower[None, ...]) / (counts.sum(axis=-1, keepdims=True) + 20)
        assert np.allclose(probability.sum(axis=-1), 1)
        probabilities.append(probability)
    logs = tuple(np.log(p).ravel() for p in probabilities)
    return probabilities, logs, hashlib.sha256(b''.join(p.astype('<f8').tobytes() for p in probabilities)).hexdigest()


def pool_counts(pi):
    counts = [1] * len(pi)
    for _ in range(82 - len(pi)):
        counts[max(range(len(pi)), key=lambda l: pi[l] / (counts[l] + 1))] += 1
    return counts


def draw_key(rng, pi):
    initial = rng.sample(range(83), 83)
    multiset = [l for l, count in enumerate(pool_counts(pi)) for _ in range(count)]
    rng.shuffle(multiset)
    return initial, [-1] + multiset


def encrypt(plain, initial, mapping, rng):
    raw, ranks = [], []
    for text in plain:
        deck, out, codes = initial[:], [], []
        for letter in text:
            r = rng.choice([k for k in range(1, 83) if mapping[k] == letter])
            c = deck.pop(r)
            deck.insert(0, c)
            out.append(c)
            codes.append(r)
        raw.append(out)
        ranks.append(codes)
    return raw, ranks


def fixtures(probabilities):
    from experiments.collapsed_rank.engine import normalize
    source_path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(source_path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    source, h = normalize(source_path)
    assert h == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    positives, controls = [], []
    for i in range(4):
        rng = random.Random(seed('plant', i))
        initial, mapping = draw_key(rng, probabilities[0])
        offset, plain = None, []
        if i < 2:
            for n in LENGTHS:
                row = []
                for _ in range(n):
                    order = min(3, len(row))
                    p = probabilities[order]
                    if order:
                        p = p[tuple(row[-order:])]
                    row.append(rng.choices(range(26), weights=p, k=1)[0])
                plain.append(row)
        else:
            offset = rng.randrange(len(source) - 1036 + 1)
            at = offset
            for n in LENGTHS:
                plain.append(source[at:at + n].tolist())
                at += n
        raw, ranks = encrypt(plain, initial, mapping, rng)
        positive = {'kind': 'positive', 'index': i, 'initial': initial, 'F': mapping,
                    'source_offset': offset, 'plain': plain, 'raw': raw, 'ranks': ranks}
        positive['key_sha256'] = digest({'Q': initial, 'F': mapping})
        positives.append(positive)
        crng = random.Random(seed('control', i))
        shuffled = [row[:] for row in plain]
        for row in shuffled:
            crng.shuffle(row)
        cq, cf = draw_key(crng, probabilities[0])
        craw, crank = encrypt(shuffled, cq, cf, crng)
        control = {'kind': 'control', 'index': i, 'initial': cq, 'F': cf, 'source_offset': None,
                   'plain': shuffled, 'raw': craw, 'ranks': crank,
                   'key_sha256': digest({'Q': cq, 'F': cf})}
        controls.append(control)
    return positives + controls


def layout(rows):
    lengths = np.array(list(map(len, rows)), dtype=np.int64)
    starts = np.concatenate((np.zeros(1, dtype=np.int64), np.cumsum(lengths)[:-1]))
    return np.concatenate([np.array(row, dtype=np.int64) for row in rows]), starts, lengths


@njit
def ranks(raw, starts, lengths, initial):
    n = len(initial)
    codes = np.empty(len(raw), dtype=np.int64)
    for start, length in zip(starts, lengths):
        positions = np.empty(n, dtype=np.int64)
        for k in range(n):
            positions[initial[k]] = k
        for t in range(start, start + length):
            c = raw[t]
            r = positions[c]
            codes[t] = r
            for other in range(n):
                if positions[other] < r:
                    positions[other] += 1
            positions[c] = 0
    return codes


@njit
def likelihood(codes, starts, lengths, mapping, logs, order):
    a = len(logs[0])
    counts = np.zeros(a, dtype=np.int64)
    for r in range(1, len(mapping)):
        counts[mapping[r]] += 1
    if np.any(counts == 0):
        return -np.inf
    cost = np.log(counts.astype(np.float64))
    total = 0.0
    for start, length in zip(starts, lengths):
        for offset in range(length):
            t = start + offset
            if codes[t] == 0:
                return -np.inf
            letter = mapping[codes[t]]
            k = min(order, offset)
            index = 0
            for j in range(t - k, t + 1):
                index = index * a + mapping[codes[j]]
            total += logs[k][index] - cost[letter]
    return total


@njit
def categorical(weights):
    total = np.sum(weights)
    value = np.random.random() * total
    cumulative = 0.0
    for i in range(len(weights)):
        cumulative += weights[i]
        if cumulative > value:
            return i
    return len(weights) - 1


@njit
def posterior(row, mapping, pi, A):
    n, a, m = len(mapping), len(pi), len(row)
    counts = np.zeros(a, dtype=np.int64)
    for r in range(1, n):
        counts[mapping[r]] += 1
    tail = np.zeros((n + 1, a), dtype=np.float64)
    for r in range(n - 1, -1, -1):
        tail[r] = tail[r + 1]
        if r:
            tail[r, mapping[r]] += 1.0 / counts[mapping[r]]
    recent = np.empty(n, dtype=np.int64)
    s = 0
    seen = np.zeros(n, dtype=np.int64)
    sizes = np.zeros(m, dtype=np.int64)
    fresh = np.zeros(m, dtype=np.int64)
    alpha = np.zeros((m, a), dtype=np.float64)
    logz = 0.0
    for t in range(m):
        c = row[t]
        sizes[t] = s
        emission = np.zeros(a, dtype=np.float64)
        if seen[c]:
            r = 0
            while recent[r] != c:
                r += 1
            if r:
                emission[mapping[r]] = 1.0 / counts[mapping[r]]
            for j in range(r, 0, -1):
                recent[j] = recent[j - 1]
        else:
            fresh[t] = 1
            emission = tail[s] / (n - s)
            for j in range(s, 0, -1):
                recent[j] = recent[j - 1]
            s += 1
            seen[c] = 1
        recent[0] = c
        weights = pi.copy() if t == 0 else alpha[t - 1] @ A
        weights *= emission
        scale = np.sum(weights)
        if scale <= 0:
            return np.full(n, -1, dtype=np.int64), -np.inf
        alpha[t] = weights / scale
        logz += np.log(scale)
    text = np.zeros(m, dtype=np.int64)
    for t in range(m - 1, -1, -1):
        weights = alpha[t].copy()
        if t + 1 < m:
            weights *= A[:, text[t + 1]]
        text[t] = categorical(weights)
    indices = np.zeros(m, dtype=np.int64)
    for t in range(m):
        if fresh[t]:
            candidates = np.zeros(n, dtype=np.float64)
            for r in range(max(1, sizes[t]), n):
                if mapping[r] == text[t]:
                    candidates[r] = 1.0
            if np.sum(candidates) == 0:
                return np.full(n, -1, dtype=np.int64), -np.inf
            indices[t] = categorical(candidates) - sizes[t]
    shuffled = np.random.permutation(n)
    initial = np.empty(n, dtype=np.int64)
    used = 0
    for c in shuffled:
        if seen[c] == 0:
            initial[used] = c
            used += 1
    for t in range(m - 1, -1, -1):
        if fresh[t]:
            j = indices[t]
            for k in range(used, j, -1):
                initial[k] = initial[k - 1]
            initial[j] = row[t]
            used += 1
    return initial, logz


@njit
def search(raw, starts, lengths, pi, A, logs, number, steps):
    np.random.seed(number)
    counts = np.ones(26, dtype=np.int64)
    for _ in range(56):
        l = np.argmax(pi / (counts + 1))
        counts[l] += 1
    mapping = np.empty(83, dtype=np.int64)
    mapping[0] = -1
    multiset = np.empty(82, dtype=np.int64)
    at = 0
    for l in range(26):
        for _ in range(counts[l]):
            multiset[at] = l
            at += 1
    np.random.shuffle(multiset)
    mapping[1:] = multiset
    initial = np.random.permutation(83)
    while np.any(raw[starts] == initial[0]):
        np.random.shuffle(initial)
    codes = ranks(raw, starts, lengths, initial)
    current = likelihood(codes, starts, lengths, mapping, logs, 3)
    best, bestq, bestf = current, initial.copy(), mapping.copy()
    # attempted, valid, accepted for each of posterior Q / local Q / F.
    counters = np.zeros((3, 3), dtype=np.int64)
    trace = np.zeros(((steps + 999) // 1000, 5), dtype=np.float64)
    posterior_failures = 0
    for step in range(steps):
        temperature = 8.0 * np.exp(np.log(1 / 8.0) * step / max(steps - 1, 1))
        u = np.random.random()
        kind = 0 if u < .1 else (1 if u < .55 else 2)
        counters[kind, 0] += 1
        q, f, trialcodes = initial.copy(), mapping.copy(), codes
        correction = 0.0
        possible = True
        if kind == 0:
            panel = np.random.randint(len(starts))
            start, length = starts[panel], lengths[panel]
            q, logz = posterior(raw[start:start + length], mapping, pi, A)
            if not np.isfinite(logz):
                possible = False
                posterior_failures += 1
            else:
                trialcodes = ranks(raw, starts, lengths, q)
                one_start = np.array([start])
                one_length = np.array([length])
                correction = (likelihood(trialcodes, one_start, one_length, f, logs, 1)
                              - likelihood(codes, one_start, one_length, f, logs, 1))
        elif kind == 1:
            i, j = np.random.randint(83), np.random.randint(83)
            q[i], q[j] = q[j], q[i]
            if np.any(raw[starts] == q[0]):
                possible = False
            else:
                trialcodes = ranks(raw, starts, lengths, q)
        else:
            r = np.random.randint(1, 83)
            if np.random.random() < .8:
                f[r] = np.random.randint(26)
            else:
                other = np.random.randint(1, 83)
                f[r], f[other] = f[other], f[r]
        trial = likelihood(trialcodes, starts, lengths, f, logs, 3) if possible else -np.inf
        if np.isfinite(trial):
            counters[kind, 1] += 1
            ratio = (trial - current) / temperature - correction
            if np.log(np.random.random()) < min(0.0, ratio):
                counters[kind, 2] += 1
                current, initial, mapping, codes = trial, q, f, trialcodes
                if current > best:
                    best, bestq, bestf = current, initial.copy(), mapping.copy()
        if (step + 1) % 1000 == 0 or step + 1 == steps:
            index = step // 1000
            trace[index, 0] = step + 1
            trace[index, 1] = current
            trace[index, 2] = best
            trace[index, 3] = np.sum(counters[:, 2])
            trace[index, 4] = counters[0, 2]
    return best, bestq, bestf, current, initial, mapping, counters, trace, posterior_failures
