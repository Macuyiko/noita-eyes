"""Independent exhaustive checks of the partial-assignment pruning routine."""
import itertools
import random
import sys
import time
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.exact_affine_pruned.run import injective_assignment


class PruningChecks(unittest.TestCase):
    def test_random_forms_against_exhaustive_assignments(self):
        rng = random.Random(2026102719)
        for variables in range(4):
            for _ in range(32):
                forms = np.array([[rng.randrange(5) for _ in range(variables + 1)]
                                  for _ in range(5)], dtype=np.int64)
                possible = False
                for parameters in itertools.product(range(5), repeat=variables):
                    values = (forms[:, :-1] @ np.array(parameters, dtype=np.int64) + forms[:, -1]) % 5
                    if len(set(values.tolist())) == 5:
                        possible = True
                        break
                status, found, _ = injective_assignment(forms, 5, 100_000, time.monotonic() + 60)
                self.assertEqual(status, 'FOUND' if possible else 'EXHAUSTED')
                if found is not None:
                    values = (forms[:, :-1] @ found + forms[:, -1]) % 5
                    self.assertEqual(len(set(values.tolist())), 5)

    def test_disconnected_component_embedding(self):
        forms = np.array([[0, 0, 0], [0, 0, 1], [1, 0, 0],
                          [1, 0, 1], [0, 1, 0]], dtype=np.int64)
        status, found, nodes = injective_assignment(forms, 5, 100, time.monotonic() + 60)
        self.assertEqual(status, 'FOUND')
        self.assertEqual(found.tolist(), [2, 4])
        self.assertLessEqual(nodes, 10)

    def test_budget_is_unknown_not_exclusion(self):
        forms = np.array([[0, 0], [1, 0]], dtype=np.int64)
        status, found, nodes = injective_assignment(forms, 5, 0, time.monotonic() + 60)
        self.assertEqual((status, found, nodes), ('UNKNOWN', None, 0))


if __name__ == '__main__':
    unittest.main()
