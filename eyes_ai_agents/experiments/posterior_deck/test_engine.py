"""N57 pre-fit exhaustive law/flow and independent mechanics checks."""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.posterior_deck import check as c, engine as e


def main():
    output = ROOT / 'results/posterior_deck_preflight.json'
    assert not output.exists()
    tiny = c.tiny_suite()
    probabilities, logs, model_hash = e.model()
    independent = c.model()
    assert all(np.array_equal(a, b) for a, b in zip(probabilities, independent))
    posterior_samples = 0
    for i in range(128):
        rng = random.Random(e.seed('preflight', i))
        q, f = e.draw_key(rng, probabilities[0])
        text = [[rng.randrange(26) for _ in range(3 + i % 15)] for _ in range(2)]
        raw, actual_ranks = e.encrypt(text, q, f, rng)
        arrays = e.layout(raw)
        codes = e.ranks(*arrays, np.array(q))
        assert codes.tolist() == sum(actual_ranks, []) == sum([c.physical(row, q) for row in raw], [])
        for order in (1, 3):
            compiled = e.likelihood(codes, arrays[1], arrays[2], np.array(f), logs, order)
            scalar = c.score(raw, q, f, probabilities, order)[0]
            assert abs(compiled - scalar) < 1e-9
        if i < 64:
            proposed, logz = e.posterior(np.array(raw[0]), np.array(f), probabilities[0], probabilities[1])
            assert sorted(proposed.tolist()) == list(range(83))
            assert abs(logz - c.collapsed(raw[0], f, probabilities[0], probabilities[1])) < 1e-9
            assert math.isfinite(c.score([raw[0]], proposed.tolist(), f, probabilities, 1)[0])
            permutation = rng.sample(range(83), 83)
            transported_q = [permutation[x] for x in q]
            transported_raw = [[permutation[x] for x in row] for row in raw]
            transformed = c.score(transported_raw, transported_q, f, probabilities)
            original = c.score(raw, q, f, probabilities)
            assert transformed == original
            posterior_samples += 1
    # Warm the full compiled kernel before timed worker searches; no calibration truth used.
    warm = e.search(*arrays, probabilities[0], probabilities[1], logs, 123, 1)
    assert math.isfinite(warm[0])
    negatives = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            negatives.append(name)
            return
        raise AssertionError(name + ' unexpectedly accepted')
    def equal(a, b):
        assert a == b
    reject('duplicate_Q', lambda: c.validate_key([0] * 83, f))
    reject('missing_F_letter', lambda: c.validate_key(q, [-1] + [0] * 82))
    reject('allowed_rank0', lambda: c.validate_key(q, [0] + f[1:]))
    reject('tempered_anchor_correction', lambda: equal(tiny['wrong_tempered_correction_flow_failures'], 0))
    fixture_pi = [c.F(1, 2), c.F(1, 2)]
    fixture_A = [fixture_pi, fixture_pi]
    from itertools import permutations
    probs = [c.raw_probability([0], key, [-1, 0, 1], fixture_pi, fixture_A) for key in permutations(range(3))]
    joint = sum(x * x for x in probs) / 6
    product = (sum(probs) / 6) ** 2
    reject('shared_joint_as_product', lambda: equal(joint, product))
    without_carriers = scalar + sum(math.log(c.Counter(f[1:])[l]) for row in text for l in row)
    reject('omitted_carriers', lambda: equal(without_carriers, scalar))
    reject('suffix_contamination', lambda: equal(sum(2 * n // 3 for n in e.LENGTHS), 1036))
    report = {'status': 'PASS_PREFLIGHT', 'tiny': tiny, 'physical_score_cases': 128,
              'posterior_sample_checks': posterior_samples, 'global_conjugations': 64,
              'negative_fixtures': negatives, 'model_sha256': model_hash,
              'hashes': {p.relative_to(ROOT).as_posix(): e.sha(p) for p in (
                  Path(__file__), Path(e.__file__), Path(c.__file__), Path(__file__).with_name('PROTOCOL.md'))}}
    output.write_text(json.dumps(report, indent=2) + '\n')
    print('PASS N57 preflight', {k: v for k, v in tiny.items() if k != 'fixtures'}, e.sha(output))


if __name__ == '__main__':
    main()
