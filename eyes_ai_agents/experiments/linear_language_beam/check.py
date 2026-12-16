"""N55 independent original-equation, literal-prefix and scalar trace checks."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.source_linear import check as linear

sha, digest = linear.sha, linear.digest


def original(events, text, p, a):
    rows = []
    for event, letter in zip(events, text):
        previous, current = int(event[2]), int(event[3])
        row = [0] * (p - 2 + a + 1)
        for label, sign in ((current, 1), (previous, -1)):
            if label < 2:
                row[-1] -= sign * label
            else:
                row[label - 2] += sign
        row[p - 2 + letter] -= 1
        rows.append([v % p for v in row])
    return rows


def necessary(events, text, p, a):
    n = p - 2 + a
    consistent, known, rows = linear.rref(original(events, text, p, a), n, p)
    if not consistent:
        return False, known
    affine = [[int(i == j) for j in range(n)] + [0] for i in range(n)]
    for row in rows:
        pivot = next((j for j in reversed(range(n)) if row[j]), None)
        if pivot is not None:
            affine[pivot] = [(-v) % p for v in row]
            affine[pivot][pivot] = 0
            affine[pivot][-1] = row[-1]
    q = [[0] * (n + 1), [0] * n + [1]] + affine[:p - 2]
    increments = affine[p - 2:]
    valid = len({tuple(row) for row in q}) == p
    valid &= len({tuple(row) for row in increments}) == a
    valid &= all(any(row) for row in increments)
    return valid, known


def literal_keys(events, text, p=5, a=2):
    count = 0
    for tail in itertools.permutations(range(2, p)):
        q = [0, 1] + list(tail)
        for s in itertools.permutations(range(1, p), a):
            if all((q[int(event[3])] - q[int(event[2])]) % p == s[letter] for event, letter in zip(events, text)):
                count += 1
    return count


def scalar_score(events, text, unigram, quad):
    a = len(unigram)
    contexts, total = {}, 0.0
    for event, c in zip(events, text):
        panel, t = int(event[0]), int(event[1])
        context = contexts.setdefault(panel, [])
        if t < 3:
            total += float(unigram[c])
        else:
            total += float(quad[((context[-3] * a + context[-2]) * a + context[-1]) * a + c])
        context.append(c)
    return total


def unpack(parents, letters, depth, rank):
    values = []
    for d in range(depth - 1, -1, -1):
        values.append(int(letters[d, rank]))
        rank = int(parents[d, rank])
    return list(reversed(values))


def trace_check(events, arrays, unigram, quad, width, budget):
    parents, letters, scores, widths, reasons = [arrays[name] for name in ('parents', 'letters', 'scores', 'widths', 'reasons')]
    assert int(widths[0]) == 1 and np.all(widths >= 0) and np.all(widths <= width)
    depths = [d for d in range(1, len(widths)) if widths[d] > 0]
    depth = max(depths, default=0)
    assert depths == list(range(1, depth + 1))
    assert reasons.shape == (len(events), 5) and int(reasons.sum()) <= budget
    contexts = np.zeros((1, int(events[:, 0].max()) + 1, 3), dtype=np.int64)
    previous_scores = np.zeros(1)
    prefix_count = 0
    for d in range(depth):
        size, before = int(widths[d + 1]), int(widths[d])
        assert int(reasons[d].sum()) == before * len(unigram)
        assert int(reasons[d, 0]) >= size
        assert np.all((parents[d, :size] >= 0) & (parents[d, :size] < before))
        assert np.all((letters[d, :size] >= 0) & (letters[d, :size] < len(unigram)))
        panel, t = map(int, events[d, :2])
        next_contexts = np.zeros((size, contexts.shape[1], 3), dtype=np.int64)
        next_scores = np.zeros(size)
        for rank in range(size):
            parent, c = int(parents[d, rank]), int(letters[d, rank])
            addition = float(unigram[c])
            if t >= 3:
                x, y, z = map(int, contexts[parent, panel])
                addition = float(quad[((x * len(unigram) + y) * len(unigram) + z) * len(unigram) + c])
            value = float(previous_scores[parent]) + addition
            assert float(scores[d, rank]) == value
            next_scores[rank] = value
            next_contexts[rank] = contexts[parent]
            next_contexts[rank, panel] = [contexts[parent, panel, 1], contexts[parent, panel, 2], c]
            if rank:
                assert scores[d, rank - 1] >= scores[d, rank]
                if scores[d, rank - 1] == scores[d, rank]:
                    assert (int(parents[d, rank - 1]), int(letters[d, rank - 1])) < (parent, c)
            prefix_count += 1
        contexts, previous_scores = next_contexts, next_scores
    return depth, prefix_count


def verify_tiny_beam(item):
    events = np.array(item['events'], dtype=np.int64)
    unigram, quad = np.array(item['unigram']), np.array(item['quad'])
    arrays = {key: np.array(item[key]) for key in ('parents', 'letters', 'scores', 'widths', 'reasons')}
    depth, count = trace_check(events, arrays, unigram, quad, item['width'], 100000)
    paths = [[]]
    for d in range(len(events)):
        candidates = []
        for parent, prefix in enumerate(paths):
            for letter in range(len(unigram)):
                text = prefix + [letter]
                valid, _ = necessary(events[:d + 1], text, 5, 2)
                if valid:
                    candidates.append((scalar_score(events[:d + 1], text, unigram, quad), parent, letter, text))
        candidates.sort(key=lambda v: (-v[0], v[1], v[2]))
        paths = [v[3] for v in candidates[:item['width']]]
        if not paths:
            assert item['status'] == 1 and depth == d
            break
        assert int(arrays['widths'][d + 1]) == len(paths)
        for rank, text in enumerate(paths):
            assert unpack(arrays['parents'], arrays['letters'], d + 1, rank) == text
    else:
        assert item['status'] == 0 and depth == len(events)
    return count


def selected_check(events, text, forms, present, p, a):
    valid, known = necessary(events, text, p, a)
    assert valid
    for c in range(p):
        expected = c if c < 2 else known[c - 2]
        actual = None if not present[c] or np.any(forms[c, :-1]) else int(forms[c, -1])
        assert actual == expected
    for c in range(a):
        expected = known[p - 2 + c]
        actual = None if np.any(forms[p + c, :-1]) else int(forms[p + c, -1])
        assert actual == expected
    for event, letter in zip(events, text):
        difference = (forms[int(event[3])].astype(np.int64) - forms[int(event[2])] - forms[p + letter]) % p
        assert not np.any(difference)


def verify_preflight(report):
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value
    assert len(report['paths']) == 128 and len(report['tiny_beams']) == 32
    states, possible_key_prefixes = 0, 0
    for item in report['paths']:
        events = np.array(item['events'], dtype=np.int64)
        for depth, recorded in enumerate(item['updates'], 1):
            text = item['letters'][:depth]
            valid, _ = necessary(events[:depth], text, 5, 2)
            keys = literal_keys(events[:depth], text)
            assert (recorded['reason'] == 0) == valid
            assert recorded['reason'] == 0 or keys == 0
            possible_key_prefixes += keys > 0
            if not recorded['reason']:
                selected_check(events[:depth], text, np.array(recorded['forms']), recorded['known'], 5, 2)
            states += 1
    prefixes = sum(verify_tiny_beam(item) for item in report['tiny_beams'])
    assert report['mechanical_reason_fixtures'] == [1, 2, 3, 4]
    assert report['hash_collision_guard_passed']
    assert report['trace_corruptions_rejected'] == ['parent', 'letter', 'score']
    assert report['budget_codes'][0:2] == [2, 2] and report['budget_codes'][-2:] == [2, 0]
    assert report['suffix_input_invariance_passed'] and report['tiny_renaming_cases'] == 16
    assert report['full_fits'] == report['target_fits'] == 0 and report['preflight_gate_passed']
    return {'affine_paths': 128, 'updates_checked': states, 'valid_key_prefix_cases': possible_key_prefixes,
            'unpruned_tiny_beams': 32, 'retained_tiny_prefixes_scalar_checked': prefixes,
            'mechanical_reason_fixtures': 4, 'hash_collision_guard': True, 'trace_corruptions': 3,
            'budget_cases': 4, 'suffix_input_invariance': True, 'tiny_renamings': 16}
