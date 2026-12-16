"""Pre-fit synthetic mechanics, missing-pattern probabilities and cache tests."""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.repeat_rank_language import run as engine
from experiments.repeat_rank_language.check import ScalarLanguage, actual_repeat_codes


def main():
    rng = random.Random(2026102712)
    raw = {name: [rng.randrange(83)] for name in engine.NAMES}
    for name in engine.NAMES:
        for _ in range(99):
            raw[name].append(rng.choice([x for x in range(83) if x != raw[name][-1]]))
    masked = engine.repeat_codes(raw)
    for _ in range(16):
        initial = rng.sample(range(83), 83)
        assert actual_repeat_codes(raw, initial) == masked
    model, scalar = engine.marginal_model('en_space'), ScalarLanguage('en_space')
    assert scalar.alphabet == model['alphabet']
    assert scalar.normalized_sha256 == model['normalized_sha256']
    assert np.allclose(scalar.probabilities, model['unigrams'])
    base, missing = model['quad_size'], model['size']
    for mask in range(16):
        for _ in range(32):
            letters = [missing if mask & (1 << i) else rng.randrange(missing) for i in range(4)]
            index = ((letters[0] * base + letters[1]) * base + letters[2]) * base + letters[3]
            assert math.isclose(scalar.quad(letters), model['quad_scores'][index], abs_tol=1e-10)
    segments = engine.training(masked)
    grams, counts, affected, sizes = engine.layout(segments)
    mono = engine.mono_table(segments, model)
    key = np.array([missing] + [rng.randrange(missing) for _ in range(82)], dtype=np.int64)
    letter_counts = np.bincount(key[np.concatenate(segments)], minlength=base)
    scores = np.array([engine.gram_score(key, gram, model['quad_scores'], base) for gram in grams])
    marks = np.zeros(len(grams), dtype=np.int64)
    touched = np.empty(len(grams), dtype=np.int64)
    trial_scores = np.empty(len(grams), dtype=float)
    for trial in range(512):
        first = rng.randrange(1, 83)
        second = -1 if trial % 2 else rng.randrange(1, 83)
        old = int(key[first])
        new = rng.randrange(missing) if second < 0 else int(key[second])
        if old == new:
            continue
        before = key.copy()
        previous = engine.score(segments, before, model)['total']
        delta, used, mass = engine.trial_delta(key, first, second, new, counts, letter_counts, grams,
            affected, sizes, model['quad_scores'], mono, base, scores, marks, trial + 1, touched, trial_scores)
        expected = engine.score(segments, key, model)['total'] - previous
        assert math.isclose(delta, expected, abs_tol=1e-8), (delta, expected)
        assert math.isclose(engine.score(segments, key, model)['total'], scalar.score(segments, key)['total'], abs_tol=1e-7)
        if trial % 3:
            letter_counts[old] -= mass
            letter_counts[new] += mass
            for item in range(used):
                scores[touched[item]] = trial_scores[item]
        else:
            key[:] = before
        assert key[0] == missing
        assert np.array_equal(letter_counts, np.bincount(key[np.concatenate(segments)], minlength=base))
        assert np.allclose(scores, [engine.gram_score(key, gram, model['quad_scores'], base) for gram in grams])
    for seed in range(3):
        total, best, _ = engine.anneal(grams, counts, affected, sizes, model['quad_scores'], mono,
                                     model['unigrams'], 2000, 2026102712 + seed)
        assert best[0] == missing
        assert math.isclose(total, scalar.score(segments, best)['total'], abs_tol=1e-7)
    print('PASS: 16 actual-deck repeat invariance checks, all 16 marginal patterns, 512 local cache trials, best-state rescoring')


if __name__ == '__main__':
    main()
