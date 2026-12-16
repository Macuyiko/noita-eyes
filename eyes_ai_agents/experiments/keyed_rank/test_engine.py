"""Synthetic-only mechanics/membership/cache/delta checks for joint moves."""
import math
import unittest

import numpy as np

from run import (layout, initial_codes, membership, adjacent_changes, trial_plain,
                 commit_code_changes, window_score, anneal)
from language import MODES, build_model, monogram_table, score_segments


def direct_codes(segments, initial):
    output = []
    for sequence in segments:
        deck = list(initial)
        for card in sequence:
            rank = deck.index(int(card))
            output.append(rank)
            deck.insert(0, deck.pop(rank))
    return np.array(output, dtype=np.int64)


class JointEngineChecks(unittest.TestCase):
    def test_accepted_rejected_moves_against_full_replay(self):
        rng = np.random.default_rng(2026102731)
        for mode in MODES:
            model = build_model(mode)
            segments = [rng.integers(0, 83, length, dtype=np.int64) for length in range(24, 33)]
            raw, starts, lengths, first, windows, pw, ps = layout(segments)
            size, count = model['size'], len(raw)
            mono = monogram_table(count, model['unigrams'])
            initial = rng.permutation(83).astype(np.int64)
            mapping = rng.integers(0, size, 83, dtype=np.int64)
            codes = initial_codes(raw, starts, lengths, initial)
            self.assertTrue(np.array_equal(codes, direct_codes(segments, initial)))
            members, code_counts, slots = membership(codes)
            plain = mapping[codes]
            letter_counts = np.bincount(plain, minlength=size).astype(np.int64)
            scores = np.array([window_score(plain, row, model['quad_scores'], size) for row in windows])
            changed, new_codes, new_letters, old_letters = [np.empty(count, dtype=np.int64) for _ in range(4)]
            letter_delta = np.zeros(size, dtype=np.int64)
            touched = np.empty(len(windows), dtype=np.int64)
            trial_scores = np.empty(len(windows), dtype=np.float64)
            marks = np.zeros(len(windows), dtype=np.int64)

            def full_score(values):
                return score_segments([values[start:start + length] for start, length in zip(starts, lengths)],
                                      model)['total']

            for step in range(1, 161):
                before_score = full_score(plain)
                q_move = step % 3 == 0
                proposed_initial, proposed_mapping = initial.copy(), mapping.copy()
                if q_move:
                    at = int(rng.integers(82))
                    used = adjacent_changes(initial, at, first, codes, mapping, changed, new_codes, new_letters)
                    proposed_initial[at], proposed_initial[at + 1] = proposed_initial[at + 1], proposed_initial[at]
                else:
                    rank = int(rng.integers(83))
                    other = int(rng.integers(83)) if step % 2 else -1
                    new = int(mapping[other]) if other >= 0 else int(rng.integers(size))
                    old = int(mapping[rank])
                    if new == old:
                        continue
                    positions = members[rank, :code_counts[rank]].tolist()
                    replacements = [new] * len(positions)
                    if other >= 0:
                        added = members[other, :code_counts[other]].tolist()
                        positions += added
                        replacements += [old] * len(added)
                    used = len(positions)
                    changed[:used], new_letters[:used] = positions, replacements
                    proposed_mapping[rank] = new
                    if other >= 0:
                        proposed_mapping[other] = old
                delta, touched_count = trial_plain(
                    plain, changed, new_letters, used, old_letters, letter_counts, letter_delta,
                    windows, pw, ps, model['quad_scores'], mono, size, scores, marks, step, touched, trial_scores)
                expected_codes = direct_codes(segments, proposed_initial)
                expected_plain = proposed_mapping[expected_codes]
                self.assertTrue(np.array_equal(plain, expected_plain), (mode, step))
                self.assertTrue(math.isclose(delta, full_score(plain) - before_score, abs_tol=1e-8))
                if step % 4:
                    initial, mapping = proposed_initial, proposed_mapping
                    if q_move:
                        commit_code_changes(codes, members, code_counts, slots, changed, new_codes, used)
                    letter_counts += letter_delta
                    for i in range(touched_count):
                        scores[touched[i]] = trial_scores[i]
                else:
                    for i in range(used):
                        plain[changed[i]] = old_letters[i]
                expected_codes = direct_codes(segments, initial)
                self.assertTrue(np.array_equal(codes, expected_codes))
                self.assertTrue(np.array_equal(plain, mapping[codes]))
                self.assertTrue(np.array_equal(code_counts, np.bincount(codes, minlength=83)))
                self.assertTrue(np.array_equal(letter_counts, np.bincount(plain, minlength=size)))
                for code in range(83):
                    locations = members[code, :code_counts[code]]
                    self.assertEqual(set(locations.tolist()), set(np.flatnonzero(codes == code).tolist()))
                    for slot, position in enumerate(locations):
                        self.assertEqual(slots[position], slot)
                expected_scores = np.array([window_score(plain, row, model['quad_scores'], size) for row in windows])
                self.assertTrue(np.allclose(scores, expected_scores, atol=1e-10))

    def test_short_anneal_best_snapshot_replays(self):
        model = build_model(MODES[0])
        rng = np.random.default_rng(2026102732)
        segments = [rng.integers(0, 83, length, dtype=np.int64) for length in (33, 37, 39)]
        arrays = layout(segments)
        score, initial, mapping, _, _ = anneal(
            *arrays, model['quad_scores'], monogram_table(sum(map(len, segments)), model['unigrams']),
            model['unigrams'], 3000, 2026102732, True)
        codes = direct_codes(segments, initial)
        decoded = mapping[codes]
        recomputed = score_segments([decoded[start:start + length] for start, length in zip(arrays[1], arrays[2])], model)
        self.assertTrue(math.isclose(score, recomputed['total'], abs_tol=1e-7))


if __name__ == '__main__':
    unittest.main()
