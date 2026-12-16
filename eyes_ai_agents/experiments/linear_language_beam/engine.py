"""N55 symbolic necessary constraints + finite language beam. Truth-free kernel."""
import hashlib
import json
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
    return int.from_bytes(hashlib.sha256(f'N55|2026102955|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def schedule(raw):
    result = []
    for panel, row in enumerate(raw.values()):
        for t in range(2 * len(row) // 3):
            result.append((panel, t, 0 if t == 0 else row[t - 1], row[t]))
    return np.array(result, dtype=np.int64).reshape((-1, 4))


@njit
def fingerprint(row):
    result = np.uint64(1469598103934665603)
    for v in row:
        result = (result ^ np.uint64(v)) * np.uint64(1099511628211)
    return result


@njit
def initial(p, a):
    forms = np.zeros((p + a, a + 1), dtype=np.int16)
    forms[1, a] = 1
    for j in range(a):
        forms[p + j, j] = 1
    known = np.zeros(p, dtype=np.uint8)
    known[:2] = 1
    hashes = np.zeros(p + a, dtype=np.uint64)
    for j in range(p + a):
        hashes[j] = fingerprint(forms[j])
    return forms, known, hashes


@njit
def advance(forms, known, hashes, previous, current, letter, p):
    a = forms.shape[1] - 1
    if not known[current]:
        for j in range(a + 1):
            forms[current, j] = (int(forms[previous, j]) + int(forms[p + letter, j])) % p
        known[current] = 1
        hashes[current] = fingerprint(forms[current])
        for j in range(p):
            if j != current and known[j] and hashes[current] == hashes[j] and np.all(forms[current] == forms[j]):
                return 2
        return 0
    row = np.zeros(a + 1, dtype=np.int64)
    for j in range(a + 1):
        row[j] = (int(forms[current, j]) - int(forms[previous, j]) - int(forms[p + letter, j])) % p
    pivot = -1
    for j in range(a):
        if row[j]:
            pivot = j
            break
    if pivot < 0:
        return 1 if row[a] else 0
    inverse = 0
    for j in range(1, p):
        if row[pivot] * j % p == 1:
            inverse = j
            break
    row = row * inverse % p
    for i in range(p + a):
        factor = int(forms[i, pivot])
        if factor:
            for j in range(a + 1):
                forms[i, j] = (int(forms[i, j]) - factor * row[j]) % p
        hashes[i] = fingerprint(forms[i])
    for i in range(p):
        if known[i]:
            for j in range(i):
                if known[j] and hashes[i] == hashes[j] and np.all(forms[i] == forms[j]):
                    return 2
    for i in range(a):
        if not np.any(forms[p + i]):
            return 3
        for j in range(i):
            if hashes[p + i] == hashes[p + j] and np.all(forms[p + i] == forms[p + j]):
                return 4
    return 0


@njit
def beam(events, panels, p, log_unigram, quad, width, budget):
    a, steps = len(log_unigram), len(events)
    forms = np.zeros((width, p + a, a + 1), dtype=np.int16)
    known = np.zeros((width, p), dtype=np.uint8)
    hashes = np.zeros((width, p + a), dtype=np.uint64)
    forms[0], known[0], hashes[0] = initial(p, a)
    contexts = np.zeros((width, panels, 3), dtype=np.int64)
    scores = np.zeros(width, dtype=np.float64)
    parents = np.full((steps, width), -1, dtype=np.int32)
    letters = np.full((steps, width), -1, dtype=np.int16)
    score_trace = np.full((steps, width), -np.inf, dtype=np.float64)
    widths = np.zeros(steps + 1, dtype=np.int32)
    widths[0] = 1
    reasons = np.zeros((steps, 5), dtype=np.int64)
    count, depth, tested, status = 1, 0, 0, 0  #0complete,1empty,2budget
    for d in range(steps):
        panel, t, previous, current = events[d]
        parent_ids = np.empty(width * a, dtype=np.int32)
        proposed_letters = np.empty(width * a, dtype=np.int16)
        proposed_scores = np.empty(width * a, dtype=np.float64)
        valid, limited = 0, False
        for parent in range(count):
            for letter in range(a):
                if tested >= budget:
                    limited = True
                    break
                tested += 1
                f, k, h = forms[parent].copy(), known[parent].copy(), hashes[parent].copy()
                reason = advance(f, k, h, previous, current, letter, p)
                reasons[d, reason] += 1
                if reason:
                    continue
                addition = log_unigram[letter]
                if t >= 3:
                    x, y, z = contexts[parent, panel]
                    addition = quad[((x * a + y) * a + z) * a + letter]
                parent_ids[valid] = parent
                proposed_letters[valid] = letter
                proposed_scores[valid] = scores[parent] + addition
                valid += 1
            if limited:
                break
        if limited:
            status = 2
            break
        if not valid:
            status = 1
            break
        # Stable generation order is parent index then alphabetical letter.
        ordering = np.argsort(-proposed_scores[:valid], kind='mergesort')
        take = min(width, valid)
        next_forms = np.zeros_like(forms)
        next_known = np.zeros_like(known)
        next_hashes = np.zeros_like(hashes)
        next_contexts = np.zeros_like(contexts)
        next_scores = np.zeros_like(scores)
        for rank in range(take):
            child = ordering[rank]
            parent, letter = parent_ids[child], proposed_letters[child]
            next_forms[rank] = forms[parent]
            next_known[rank] = known[parent]
            next_hashes[rank] = hashes[parent]
            # Deterministic reconstruction of an already counted child, not another proposal.
            assert advance(next_forms[rank], next_known[rank], next_hashes[rank], previous, current, letter, p) == 0
            next_contexts[rank] = contexts[parent]
            next_contexts[rank, panel, 0] = contexts[parent, panel, 1]
            next_contexts[rank, panel, 1] = contexts[parent, panel, 2]
            next_contexts[rank, panel, 2] = letter
            next_scores[rank] = proposed_scores[child]
            parents[d, rank], letters[d, rank], score_trace[d, rank] = parent, letter, next_scores[rank]
        forms, known, hashes, contexts, scores = next_forms, next_known, next_hashes, next_contexts, next_scores
        count, depth = take, d + 1
        widths[depth] = count
    return (status, depth, tested, forms[0], known[0], scores[0], parents, letters, score_trace, widths, reasons)


def path(parents, letters, depth, rank=0):
    result = []
    for d in reversed(range(depth)):
        result.append(int(letters[d, rank]))
        rank = int(parents[d, rank])
    return list(reversed(result))


def project_key(forms, known, p):
    q = [None] * p
    for i in range(p):
        if known[i] and not np.any(forms[i, :-1]):
            q[i] = int(forms[i, -1])
    s = [None if np.any(row[:-1]) else int(row[-1]) for row in forms[p:]]
    return {'q': q, 's': s}
