"""Ciphertext-independent checks of the conditional initial-order derivation."""
import random
import unittest


def ranks(sequence, initial, direction):
    deck = list(initial)
    output = []
    for card in sequence:
        rank = deck.index(card)
        output.append(rank)
        deck.pop(rank)
        if direction == 'front':
            deck.insert(0, card)
        else:
            deck.append(card)
    return output


class InitialKeyChecks(unittest.TestCase):
    def test_repeat_rank_is_key_independent(self):
        rng = random.Random(2026102727)
        for _ in range(24):
            initial = rng.sample(range(83), 83)
            sequence = [rng.randrange(83) for _ in range(137)]
            for direction in ('front', 'back'):
                emitted = ranks(sequence, initial, direction)
                previous = {}
                for position, card in enumerate(sequence):
                    if card in previous:
                        distinct = len(set(sequence[previous[card] + 1:position]))
                        self.assertEqual(emitted[position], distinct if direction == 'front' else 82 - distinct)
                    previous[card] = position

    def test_adjacent_key_swap_has_one_local_effect(self):
        rng = random.Random(2026102728)
        for _ in range(32):
            initial = rng.sample(range(83), 83)
            at = rng.randrange(82)
            first, second = initial[at:at + 2]
            swapped = initial[:]
            swapped[at], swapped[at + 1] = swapped[at + 1], swapped[at]
            for _ in range(9):
                sequence = [rng.randrange(83) for _ in range(rng.randrange(1, 138))]
                a = sequence.index(first) if first in sequence else float('inf')
                b = sequence.index(second) if second in sequence else float('inf')
                for direction in ('front', 'back'):
                    expected = ranks(sequence, initial, direction)
                    if a < b:
                        expected[a] += 1
                    elif b < a:
                        expected[b] -= 1
                    self.assertEqual(ranks(sequence, swapped, direction), expected)

    def test_endpoint_direction_reversal_equivalence(self):
        rng = random.Random(2026102729)
        for _ in range(32):
            initial = rng.sample(range(83), 83)
            sequence = [rng.randrange(83) for _ in range(137)]
            front = ranks(sequence, initial, 'front')
            back = ranks(sequence, initial[::-1], 'back')
            self.assertEqual(back, [82 - value for value in front])


if __name__ == '__main__':
    unittest.main()
