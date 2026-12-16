"""Synthetic-only inverse checks of the three frozen codec definitions."""
import random
import unittest

from run import CODECS, NAMES, encode, transform


class CodecChecks(unittest.TestCase):
    def test_random_general_code_inverse(self):
        rng = random.Random(2026102724)
        for codec in CODECS:
            for length in (1, 83, 137):
                codes = {name: [rng.randrange(83) for _ in range(length)] for name in NAMES}
                cipher = {name: encode(values, codec) for name, values in codes.items()}
                self.assertEqual(transform(cipher, codec), codes)

    def test_nonrepeat_code_domains(self):
        rng = random.Random(2026102725)
        for codec in CODECS:
            domain = list(range(82)) if codec == 'move_back' else list(range(1, 83))
            for _ in range(8):
                sequence = encode([rng.choice(domain) for _ in range(200)], codec)
                self.assertFalse(any(a == b for a, b in zip(sequence, sequence[1:])))


if __name__ == '__main__':
    unittest.main()
