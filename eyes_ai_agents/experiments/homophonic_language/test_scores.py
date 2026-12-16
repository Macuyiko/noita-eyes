"""Synthetic-only checks of cached mutation deltas and objective degeneracy."""
import math
import unittest

import numpy as np

from language import MODES, build_model, monogram_table, score_segments
from run import layout, gram_score, trial_delta, sanity


class ScoreChecks(unittest.TestCase):
    def test_mutation_delta_matches_full_recomputation(self):
        rng = np.random.default_rng(2026102721)
        for mode in MODES:
            model = build_model(mode)
            segments = [rng.integers(0, 83, length, dtype=np.int64) for length in (33, 35, 39)]
            grams, counts, affected, sizes = layout(segments)
            mono = monogram_table(sum(map(len, segments)), model['unigrams'])
            key = rng.integers(0, model['size'], 83, dtype=np.int64)
            for stamp in range(1, 97):
                before = key.copy()
                first = int(rng.integers(83))
                second = int(rng.integers(83)) if stamp % 2 else -1
                new = int(key[second]) if second >= 0 else int(rng.integers(model['size']))
                if new == key[first]:
                    continue
                decoded = [key[seq] for seq in segments]
                letter_counts = np.bincount(np.concatenate(decoded), minlength=model['size']).astype(np.int64)
                scores = np.array([gram_score(key, gram, model['quad_scores'], model['size']) for gram in grams])
                delta, _, _ = trial_delta(
                    key, first, second, new, counts, letter_counts, grams, affected, sizes,
                    model['quad_scores'], mono, model['size'], scores,
                    np.zeros(len(grams), dtype=np.int64), stamp,
                    np.empty(len(grams), dtype=np.int64), np.empty(len(grams), dtype=np.float64))
                old_score = score_segments([before[seq] for seq in segments], model)['total']
                new_score = score_segments([key[seq] for seq in segments], model)['total']
                self.assertTrue(math.isclose(delta, new_score - old_score, abs_tol=1e-8), mode)

    def test_reserved_text_beats_constants_and_unigrams(self):
        lengths = dict(zip(('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5'),
                           (99, 103, 118, 102, 137, 124, 119, 120, 114)))
        for mode in MODES:
            self.assertTrue(sanity(build_model(mode), lengths, 2026102722)['passed'], mode)


if __name__ == '__main__':
    unittest.main()
