"""Synthetic-only tests of two-key cache, buckets, tempering and resources."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.mixed_autokey import run as driver
from experiments.mixed_autokey import engine
from experiments.mixed_autokey.check import ScalarModel, decode, encode, regenerate, NAMES, LENGTHS


def main():
    rng = np.random.default_rng(2026102722)
    model = driver.old.build_model('en_space')
    segments = [rng.integers(83, size=12 + i).tolist() for i in range(9)]
    layout = engine.make_layout(segments)
    mono = driver.old.monogram_table(len(layout.current), model['unigrams'])
    state = engine.initialize(layout, model['unigrams'], model['quad_scores'], mono, 2026102722)
    scratch = engine.scratch_for(layout, model['size'])

    def score(q, key):
        codes = (q[layout.current] - q[layout.previous]) % 83
        letters = key[codes]
        parts, at = [], 0
        for segment in segments:
            parts.append(letters[at:at + len(segment)])
            at += len(segment)
        return driver.old.score_segments(parts, model)['total']

    def check_state():
        assert sorted(state.order.tolist()) == list(range(8))
        for r in range(8):
            assert np.array_equal(np.sort(state.q[r]), np.arange(83)) and state.q[r, :2].tolist() == [0, 1]
            codes = (state.q[r, layout.current] - state.q[r, layout.previous]) % 83
            assert np.array_equal(codes, state.codes[r])
            assert np.array_equal(state.key[r, codes], state.letters[r])
            assert np.array_equal(np.bincount(state.letters[r], minlength=model['size']), state.counts[r])
            for code in range(83):
                positions = state.buckets[r, code, :state.bucket_sizes[r, code]]
                assert np.array_equal(np.sort(positions), np.flatnonzero(codes == code))
                assert all(state.slots[r, position] == slot for slot, position in enumerate(positions))
            expected = np.array([engine.gram_score(state.letters[r], gram, model['quad_scores'], model['size']) for gram in layout.grams])
            assert np.allclose(expected, state.gram_scores[r], atol=1e-10)
            assert math.isclose(score(state.q[r], state.key[r]), state.scores[r], abs_tol=1e-7)
            assert math.isclose(score(state.best_q[r], state.best_key[r]), state.best_scores[r], abs_tol=1e-7)

    check_state()
    for round_index in range(128):
        engine.advance(layout, state, scratch, engine.TEMPERATURES, model['quad_scores'], mono, 1, round_index)
        check_state()
    assert sum(state.stats[:, 0]) + sum(state.stats[:, 2]) == 1024
    assert 0 < sum(state.stats[:, 1]) < sum(state.stats[:, 0])
    assert 0 < sum(state.stats[:, 3]) < sum(state.stats[:, 2])
    assert state.exchange_attempts.tolist() == [64] * 7
    assert math.isclose(engine.exchange_log_ratio(-10., -20., 1., 2.), -5.)
    print('PASS:1024mixed F/q proposals, accepted/rejected caches/buckets/counts/gauge/best keys/exchanges', flush=True)
    for _ in range(32):
        q = np.concatenate(([0, 1], rng.permutation(np.arange(2, 83)))).tolist()
        raw = {name: rng.integers(83, size=n).tolist() for name, n in zip(NAMES, LENGTHS)}
        codes = driver.codes_for(raw, q)
        assert decode(raw, q) == codes and encode(codes, q) == raw
        # Affine gauge equivalence, without changing a key after target fitting.
        transformed = [(3 * coordinate + 7) % 83 for coordinate in q]
        assert driver.codes_for(raw, transformed) == {name: [(3 * x) % 83 for x in row] for name, row in codes.items()}
    print('PASS:32full1036cell mixed-alphabet forward/inverse and affine-gauge checks', flush=True)
    lengths = dict(zip(NAMES, LENGTHS))
    for mode_index, mode in enumerate(driver.MODES):
        numeric, scalar = driver.old.build_model(mode), ScalarModel(mode)
        assert numeric['normalized_sha256'] == scalar.normalized_sha256
        for index in range(2):
            driver.passage(numeric, lengths, index)
            seed = driver.SEED + 10000 * mode_index + 100 + index
            assert driver.plant(numeric, lengths, index, seed) == regenerate(scalar, index, seed)
        print(mode, 'both frozen source lengths and independent q/carrier/plant replay pass', flush=True)
    print('PASS:pre-fit capability mechanics; no Noita or language-key fitting')


if __name__ == '__main__':
    main()
