"""Prefix-only parallel tempering with exact local mixed-alphabet updates."""
import math
from typing import NamedTuple

import numpy as np
from numba import njit

TEMPERATURES = np.array([.5, 1., 2., 4., 8., 16., 32., 64.])


class Layout(NamedTuple):
    current: np.ndarray
    previous: np.ndarray
    grams: np.ndarray
    raw_positions: np.ndarray
    raw_sizes: np.ndarray
    cell_grams: np.ndarray
    cell_sizes: np.ndarray


class State(NamedTuple):
    q: np.ndarray
    key: np.ndarray
    codes: np.ndarray
    letters: np.ndarray
    buckets: np.ndarray
    bucket_sizes: np.ndarray
    slots: np.ndarray
    counts: np.ndarray
    gram_scores: np.ndarray
    scores: np.ndarray
    order: np.ndarray
    best_q: np.ndarray
    best_key: np.ndarray
    best_scores: np.ndarray
    stats: np.ndarray
    exchange_attempts: np.ndarray
    exchange_accepts: np.ndarray


class Scratch(NamedTuple):
    positions: np.ndarray
    old_codes: np.ndarray
    old_letters: np.ndarray
    position_marks: np.ndarray
    windows: np.ndarray
    new_scores: np.ndarray
    window_marks: np.ndarray
    delta_counts: np.ndarray
    stamp: np.ndarray


def make_layout(segments):
    current, previous, grams = [], [], []
    for row in segments:
        start = len(current)
        current.extend(row)
        previous.extend([0] + list(row[:-1]))
        grams.extend([list(range(start + i, start + i + 4)) for i in range(len(row) - 3)])
    current, previous = np.array(current, dtype=np.int64), np.array(previous, dtype=np.int64)
    grams = np.array(grams, dtype=np.int64).reshape(-1, 4)
    size = len(current)
    raw_positions, raw_sizes = np.zeros((83, size), dtype=np.int64), np.zeros(83, dtype=np.int64)
    for i, (a, b) in enumerate(zip(current, previous)):
        for label in {int(a), int(b)}:
            raw_positions[label, raw_sizes[label]] = i
            raw_sizes[label] += 1
    cell_grams, cell_sizes = np.zeros((size, 4), dtype=np.int64), np.zeros(size, dtype=np.int64)
    for index, gram in enumerate(grams):
        for position in gram:
            cell_grams[position, cell_sizes[position]] = index
            cell_sizes[position] += 1
    return Layout(current, previous, grams, raw_positions, raw_sizes, cell_grams, cell_sizes)


def scratch_for(layout, alphabet_size):
    size, windows = len(layout.current), len(layout.grams)
    return Scratch(np.empty(size, dtype=np.int64), np.empty(size, dtype=np.int64),
                   np.empty(size, dtype=np.int64), np.zeros(size, dtype=np.int64),
                   np.empty(windows, dtype=np.int64), np.empty(windows),
                   np.zeros(windows, dtype=np.int64), np.zeros(alphabet_size, dtype=np.int64),
                   np.zeros(1, dtype=np.int64))


@njit
def gram_score(letters, positions, table, size):
    code = 0
    for position in positions:
        code = code * size + letters[position]
    return table[code]


@njit
def initialize(layout, probabilities, quad, mono, seed):
    np.random.seed(seed)
    n, ng, size = len(layout.current), len(layout.grams), len(probabilities)
    q = np.zeros((8, 83), dtype=np.int64)
    key = np.zeros((8, 83), dtype=np.int64)
    codes = np.zeros((8, n), dtype=np.int64)
    letters = np.zeros((8, n), dtype=np.int64)
    buckets = np.zeros((8, 83, n), dtype=np.int64)
    bucket_sizes = np.zeros((8, 83), dtype=np.int64)
    slots = np.zeros((8, n), dtype=np.int64)
    counts = np.zeros((8, size), dtype=np.int64)
    gram_scores = np.zeros((8, ng))
    scores = np.zeros(8)
    cumulative = np.cumsum(probabilities)
    for replica in range(8):
        q[replica, 1] = 1
        coordinates = np.arange(2, 83)
        np.random.shuffle(coordinates)
        q[replica, 2:] = coordinates
        for label in range(83):
            key[replica, label] = min(np.searchsorted(cumulative, np.random.random()), size - 1)
        for i in range(n):
            code = (q[replica, layout.current[i]] - q[replica, layout.previous[i]]) % 83
            letter = key[replica, code]
            codes[replica, i], letters[replica, i] = code, letter
            slot = bucket_sizes[replica, code]
            buckets[replica, code, slot], slots[replica, i] = i, slot
            bucket_sizes[replica, code] += 1
            counts[replica, letter] += 1
        for i in range(ng):
            value = gram_score(letters[replica], layout.grams[i], quad, size)
            gram_scores[replica, i] = value
            scores[replica] += value
        for letter in range(size):
            scores[replica] += mono[letter, counts[replica, letter]]
    return State(q, key, codes, letters, buckets, bucket_sizes, slots, counts, gram_scores, scores,
                 np.arange(8), q.copy(), key.copy(), scores.copy(), np.zeros((8, 4), dtype=np.int64),
                 np.zeros(7, dtype=np.int64), np.zeros(7, dtype=np.int64))


@njit
def trial(layout, state, scratch, replica, temperature, quad, mono, kind, first, second, new, logu):
    """One deterministic proposal: commit on acceptance, otherwise fully restore."""
    scratch.stamp[0] += 1
    stamp = scratch.stamp[0]
    changed = 0
    old = state.key[replica, first] if kind == 0 else state.q[replica, first]
    other = 0
    if kind == 0:
        if old == new:
            return 0., False
        state.key[replica, first] = new
        if second >= 0:
            state.key[replica, second] = old
        for k in range(state.bucket_sizes[replica, first]):
            scratch.positions[changed] = state.buckets[replica, first, k]
            changed += 1
        if second >= 0:
            for k in range(state.bucket_sizes[replica, second]):
                scratch.positions[changed] = state.buckets[replica, second, k]
                changed += 1
    else:
        if first == second:
            return 0., False
        other = state.q[replica, second]
        state.q[replica, first], state.q[replica, second] = other, old
        for label in (first, second):
            for k in range(layout.raw_sizes[label]):
                position = layout.raw_positions[label, k]
                if scratch.position_marks[position] != stamp:
                    scratch.position_marks[position] = stamp
                    scratch.positions[changed] = position
                    changed += 1
    scratch.delta_counts[:] = 0
    touched = 0
    for k in range(changed):
        position = scratch.positions[k]
        old_code, old_letter = state.codes[replica, position], state.letters[replica, position]
        scratch.old_codes[k], scratch.old_letters[k] = old_code, old_letter
        code = old_code
        if kind == 1:
            code = (state.q[replica, layout.current[position]] - state.q[replica, layout.previous[position]]) % 83
            state.codes[replica, position] = code
        letter = state.key[replica, code]
        state.letters[replica, position] = letter
        if letter != old_letter:
            scratch.delta_counts[old_letter] -= 1
            scratch.delta_counts[letter] += 1
            for index in range(layout.cell_sizes[position]):
                window = layout.cell_grams[position, index]
                if scratch.window_marks[window] != stamp:
                    scratch.window_marks[window] = stamp
                    scratch.windows[touched] = window
                    touched += 1
    delta = 0.
    size = len(state.counts[replica])
    for letter in range(size):
        change = scratch.delta_counts[letter]
        if change:
            count = state.counts[replica, letter]
            assert count + change >= 0
            delta += mono[letter, count + change] - mono[letter, count]
    for k in range(touched):
        window = scratch.windows[k]
        value = gram_score(state.letters[replica], layout.grams[window], quad, size)
        scratch.new_scores[k] = value
        delta += value - state.gram_scores[replica, window]
    accepted = delta >= 0. or logu < delta / temperature
    if accepted:
        state.counts[replica] += scratch.delta_counts
        state.scores[replica] += delta
        for k in range(touched):
            state.gram_scores[replica, scratch.windows[k]] = scratch.new_scores[k]
        if kind == 1:
            for k in range(changed):
                position = scratch.positions[k]
                previous_code, next_code = scratch.old_codes[k], state.codes[replica, position]
                if previous_code == next_code:
                    continue
                slot = state.slots[replica, position]
                last_slot = state.bucket_sizes[replica, previous_code] - 1
                last_position = state.buckets[replica, previous_code, last_slot]
                state.buckets[replica, previous_code, slot] = last_position
                state.slots[replica, last_position] = slot
                state.bucket_sizes[replica, previous_code] -= 1
                next_slot = state.bucket_sizes[replica, next_code]
                state.buckets[replica, next_code, next_slot] = position
                state.slots[replica, position] = next_slot
                state.bucket_sizes[replica, next_code] += 1
    else:
        if kind == 0:
            state.key[replica, first] = old
            if second >= 0:
                state.key[replica, second] = new
        else:
            state.q[replica, first], state.q[replica, second] = old, other
        for k in range(changed):
            position = scratch.positions[k]
            state.codes[replica, position] = scratch.old_codes[k]
            state.letters[replica, position] = scratch.old_letters[k]
    return delta, accepted


@njit
def exchange_log_ratio(score_a, score_b, temperature_a, temperature_b):
    return (score_b - score_a) * (1. / temperature_a - 1. / temperature_b)


@njit
def remember(state, temperature_index):
    replica = state.order[temperature_index]
    if state.scores[replica] > state.best_scores[temperature_index]:
        state.best_scores[temperature_index] = state.scores[replica]
        state.best_q[temperature_index] = state.q[replica]
        state.best_key[temperature_index] = state.key[replica]


@njit
def advance(layout, state, scratch, temperatures, quad, mono, proposals, round_index):
    size = len(mono)
    for t in range(8):
        replica = state.order[t]
        for _ in range(proposals):
            if np.random.random() < .6:
                kind, first, second = 0, np.random.randint(83), -1
                if np.random.random() < .8:
                    new = np.random.randint(size)
                else:
                    second = np.random.randint(83)
                    new = state.key[replica, second]
            else:
                kind, first, second, new = 1, np.random.randint(2, 83), np.random.randint(2, 83), -1
            state.stats[t, 2 * kind] += 1
            logu = math.log(max(np.random.random(), 1.e-300))
            _, accepted = trial(layout, state, scratch, replica, temperatures[t], quad, mono,
                                kind, first, second, new, logu)
            if accepted:
                state.stats[t, 2 * kind + 1] += 1
            remember(state, t)
        # Avoid accumulation of floating-point deltas over millions of proposals.
        state.scores[replica] = np.sum(state.gram_scores[replica])
        for letter in range(size):
            state.scores[replica] += mono[letter, state.counts[replica, letter]]
        remember(state, t)
    for t in range(round_index % 2, 7, 2):
        a, b = state.order[t], state.order[t + 1]
        ratio = exchange_log_ratio(state.scores[a], state.scores[b], temperatures[t], temperatures[t + 1])
        state.exchange_attempts[t] += 1
        if ratio >= 0. or math.log(max(np.random.random(), 1.e-300)) < ratio:
            state.order[t], state.order[t + 1] = b, a
            state.exchange_accepts[t] += 1
    for t in range(8):
        remember(state, t)
