"""N41 conditional whole-reserve assignment; no language or truth input."""
import hashlib
import json
import random
import time

import numpy as np
import scipy
from scipy.optimize import linear_sum_assignment

assert np.__version__ == '2.5.4' and scipy.__version__ == '1.18.1'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def tokens(raw, top_card, n):
    labels = [c for c in range(n) if c != top_card]
    indices = {c: i for i, c in enumerate(labels)}
    rows = {}
    for name, row in raw.items():
        top = top_card
        owner = {c: c for c in labels}
        events = []
        for t, c in enumerate(row):
            if c == top:
                raise ValueError('ZERO_SELECTOR_REQUIRED')
            token = owner.pop(c)
            events.append((indices[token], t % (n - 1)))
            owner[top] = token
            top = c
        rows[name] = events
    return labels, rows


def table(raw, top_card, n):
    labels, rows = tokens(raw, top_card, n)
    m = n - 1
    counts = np.zeros((m, m), dtype=np.int64)
    for events in rows.values():
        for token, t in events:
            counts[token, t] += 1
    anchor = max(range(m), key=lambda i: (np.count_nonzero(counts[i]), counts[i].sum(), -labels[i]))
    locked = np.flatnonzero(counts[anchor]).tolist()
    return labels, rows, counts, anchor, locked


def costs(counts, mask):
    m = len(counts)
    present = np.zeros(m, dtype=np.int64)
    present[mask] = 1
    offsets = (np.arange(m)[:, None] + np.arange(m)[None, :]) % m
    covered = counts @ present[offsets].T
    return counts.sum(axis=1)[:, None] - covered


def histogram(counts, q):
    result = np.zeros(len(q), dtype=np.int64)
    for i, p in enumerate(q):
        result += np.roll(counts[i], p)
    return result


def choose_mask(hist, locked, cap):
    remaining = sorted(set(range(len(hist))) - set(locked), key=lambda p: (-int(hist[p]), p))
    return sorted(locked + remaining[:cap - len(locked)])


def fit(raw, top_card, seed, n=83, cap=26, restarts=8, iterations=50, safety_seconds=600):
    labels, _, counts, anchor, locked = table(raw, top_card, n)
    m = n - 1
    if len(locked) > cap:
        return {'status': 'UNKNOWN_BOUND', 'anchor': labels[anchor], 'locked': locked, 'restarts': [], 'assignments': 0}
    free_rows = [i for i in range(m) if i != anchor]
    free_slots = list(range(1, m))
    records, best, begun = [], None, time.monotonic()
    for r in range(restarts):
        if safety_seconds is not None and time.monotonic() - begun >= safety_seconds:
            break
        rng = random.Random(seed + 1000 * r)
        mask = sorted(locked + rng.sample(sorted(set(range(m)) - set(locked)), cap - len(locked)))
        initial_mask, history = mask.copy(), []
        checksum = hashlib.sha256()
        previous_error = None
        for step in range(iterations):
            matrix = costs(counts, mask)
            row_indices, column_indices = linear_sum_assignment(matrix[np.ix_(free_rows, free_slots)])
            q = [0] * m
            for a, b in zip(row_indices, column_indices):
                q[free_rows[int(a)]] = free_slots[int(b)]
            assignment_error = int(sum(matrix[i, p] for i, p in enumerate(q)))
            hist = histogram(counts, q)
            mask = choose_mask(hist, locked, cap)
            error = int(hist.sum() - hist[mask].sum())
            assert error <= assignment_error
            assert previous_error is None or assignment_error <= previous_error
            previous_error = error
            event = {'iteration': step, 'q': q, 'mask': mask, 'assignment_error': assignment_error,
                     'error': error, 'cost_sha256': digest(matrix.tolist()), 'histogram_sha256': digest(hist.tolist())}
            checksum.update((json.dumps(event, sort_keys=True, separators=(',', ':')) + '\n').encode())
            history.append(event)
            if best is None or error < best['error']:
                best = {'restart': r, 'iteration': step, 'error': error, 'q': q.copy(), 'mask': mask.copy()}
        records.append({'restart': r, 'seed': seed + 1000 * r, 'initial_mask': initial_mask,
                        'history': history, 'stream_sha256': checksum.hexdigest()})
    return {'status': 'FINISHED' if len(records) == restarts else 'UNKNOWN_SAFETY_LIMIT',
            'seed': seed, 'given_top_card': top_card, 'labels': labels,
            'anchor': labels[anchor], 'locked': locked, 'cap': cap,
            'requested_restarts': restarts, 'requested_iterations': iterations,
            'restarts': records, 'assignments': sum(len(r['history']) for r in records), 'best': best}
