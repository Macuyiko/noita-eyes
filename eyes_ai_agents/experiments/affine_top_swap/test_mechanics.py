"""Synthetic-only forward/inverse, arithmetic and forecast checks."""
import random
import unittest

from run import NAMES, encode, decode, forecast, tiny_gate


class TopSwapChecks(unittest.TestCase):
    def test_all_tiny_bases_roundtrip(self):
        rng = random.Random(2026102734)
        for a in range(1, 5):
            for b in range(5):
                inputs = {name: [rng.randrange(5) for _ in range(27)] for name in NAMES}
                raw = {name: encode(heads, a, b, 5)[0] for name, heads in inputs.items()}
                self.assertEqual(decode(raw, {'a': a, 'b': b}, 5), inputs)

    def test_no_repeat_and_frozen_known_input_forecast(self):
        rng = random.Random(2026102735)
        for a, b in ((3, 78), (1, 5), (82, 11)):
            forbidden = pow(a, -1, 83) * (-b) % 83
            choices = [h for h in range(83) if h != forbidden]
            heads = [rng.choice(choices) for _ in range(137)]
            raw = encode(heads, a, b)[0]
            self.assertFalse(any(x == y for x, y in zip(raw, raw[1:])))
            self.assertEqual(forecast(raw[:41], heads[41:], {'a': a, 'b': b}), raw[41:])

    def test_tiny_exhaustive_gate(self):
        result = tiny_gate()
        self.assertEqual(sum(result.values()), 32)


if __name__ == '__main__':
    unittest.main()
