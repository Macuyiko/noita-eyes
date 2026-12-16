import json
import random
import tempfile
import unittest
from pathlib import Path

from eyes import (ROOT, NAMES, LENGTHS, decode_pair, parse_transcription,
                  load_corpus, validate, pattern, partial_bijection)
from audit import check_key, replay, decode, longest_common_runs, baseline


class CorpusTests(unittest.TestCase):
    def test_full_corpus_and_separate_reference(self):
        parsed, _ = parse_transcription()
        reference = json.loads((ROOT / 'data/reference_trigrams.json').read_text(encoding='utf-8'))
        self.assertEqual(parsed, load_corpus())
        self.assertEqual(parsed, reference['full'])
        self.assertEqual(tuple(map(len, (parsed[n] for n in NAMES))), LENGTHS)
        self.assertEqual(sum(map(len, parsed.values())), 1036)

    def test_triangle_order_and_coordinates(self):
        values, coordinates = decode_pair('012', '340', 6)
        self.assertEqual(values, [8, 22])  # base5 013 and 042
        self.assertEqual(coordinates, [((6, 0), (6, 1), (7, 0)),
                                       ((7, 2), (7, 1), (6, 2))])

    def test_each_glyph_used_once_and_coordinate_roundtrip(self):
        corpus, coordinates = parse_transcription()
        raw = (ROOT / 'data/raw/messages.txt').read_text(encoding='utf-8')
        blocks = {}
        name = None
        import re
        from eyes import HEADER
        for line in raw.splitlines():
            match = HEADER.fullmatch(line.strip())
            if match:
                _, side, number = match.groups()
                name = side[0] + number
                blocks[name] = []
            elif not line.strip():
                name = None
            elif name is not None and re.fullmatch(r'[0-4]+5', line.strip()):
                blocks[name].append(line.strip()[:-1])
        for name in NAMES:
            flat = [point for triple in coordinates[name] for point in triple]
            expected = [(r, c) for r, row in enumerate(blocks[name]) for c in range(len(row))]
            self.assertEqual(len(set(flat)), len(flat))
            self.assertEqual(set(flat), set(expected))
            digits = [''.join(blocks[name][r][c] for r, c in triple)
                      for triple in coordinates[name]]
            self.assertEqual([int(s, 5) for s in digits], corpus[name])

    def test_reject_incomplete_or_invalid_triangles(self):
        for top, bottom in [('0', '0'), ('012', '3'), ('015', '340'), ('', '')]:
            with self.subTest(top=top, bottom=bottom), self.assertRaises(ValueError):
                decode_pair(top, bottom)

    def test_reject_truncated_W1_and_bad_labels(self):
        corpus = load_corpus()
        corpus['W1'] = corpus['W1'][:64]
        with self.assertRaises(ValueError):
            validate(corpus)
        for bad in [True, 83, -1, '5']:
            corpus = load_corpus()
            corpus['E1'][0] = bad
            with self.assertRaises(ValueError):
                validate(corpus)

    def test_parser_does_not_silently_skip_invalid_rows(self):
        raw = (ROOT / 'data/raw/messages.txt').read_text(encoding='utf-8')
        row = raw.split('Message 0 (East 1)\n')[1].splitlines()[0]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'bad.txt'
            path.write_text(raw.replace(row, row[:-1] + '6', 1), encoding='utf-8')
            with self.assertRaises(ValueError):
                parse_transcription(path)

    def test_full_schema_required(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'masked.json'
            path.write_text(json.dumps({'schema': 'masked', 'full': load_corpus()}))
            with self.assertRaises(ValueError):
                load_corpus(path)


class StructureTests(unittest.TestCase):
    def test_pattern(self):
        self.assertEqual(pattern([7, 3, 7, 9, 3]), (0, 1, 0, 2, 1))
        self.assertEqual(pattern([]), ())

    def test_partial_bijection_does_not_complete_paths(self):
        self.assertEqual(partial_bijection([1, 2, 1], [2, 3, 2]), {1: 2, 2: 3})
        self.assertIsNone(partial_bijection([1, 1], [2, 3]))
        self.assertIsNone(partial_bijection([1, 2], [3, 3]))
        with self.assertRaises(ValueError):
            partial_bijection([1], [])

    def test_isomorph_equivalence_on_random_small_windows(self):
        rng = random.Random(20261025)
        for _ in range(500):
            a = [rng.randrange(4) for _ in range(8)]
            b = [rng.randrange(4) for _ in range(8)]
            self.assertEqual(partial_bijection(a, b) is not None, pattern(a) == pattern(b))

    def test_longest_common_runs_against_brute_force(self):
        rng = random.Random(13)
        for _ in range(50):
            a = [rng.randrange(3) for _ in range(9)]
            b = [rng.randrange(3) for _ in range(8)]
            matches = []
            for i in range(len(a)):
                for j in range(len(b)):
                    length = 0
                    while i + length < len(a) and j + length < len(b) and a[i + length] == b[j + length]:
                        length += 1
                    if length:
                        matches.append([i, j, length])
            maximum = max((x[2] for x in matches), default=0)
            expected = sorted(x for x in matches if x[2] == maximum)
            self.assertEqual(sorted(longest_common_runs(a, b)), expected)


class WitnessTests(unittest.TestCase):
    def test_planted_inverse_and_forward_on_random_keys(self):
        rng = random.Random(19)
        for _ in range(30):
            deck = list(range(7))
            rng.shuffle(deck)
            ops = []
            for head in rng.sample(range(7), 4):
                op = list(range(7))
                rng.shuffle(op)
                at = op.index(head)
                op[0], op[at] = op[at], op[0]
                ops.append(op)
            schedule = [rng.randrange(4) for _ in range(30)]
            ciphertext = replay(schedule, deck, ops)
            self.assertEqual(decode(ciphertext, deck, ops), (schedule, None))

    def test_missing_head_abstains_and_duplicate_heads_rejected(self):
        self.assertEqual(decode([0, 2], [0, 1, 2], [[0, 1, 2]]), ([0], 1))
        with self.assertRaises(ValueError):
            check_key([0, 1, 2], [[0, 1, 2], [0, 2, 1]])
        with self.assertRaises(ValueError):
            check_key([0, 1, 2], [[0, 0, 2]])
        with self.assertRaises(ValueError):
            replay([5], [0, 1, 2], [[0, 1, 2]])

    def test_fitted_examples_have_only_the_claimed_scope(self):
        result = baseline()
        self.assertEqual(result['total'], 1036)
        self.assertEqual(result['body_total'], 1027)
        self.assertEqual(result['alphabet'], list(range(83)))
        self.assertEqual(result['adjacent_doubles_within_panels'], 0)
        self.assertTrue(result['all_panels_positions_1_to_3_equal_66_5'])
        prefix = result['witnesses']['prefix_fit']
        self.assertEqual(prefix['fitted_cells'], 477)
        self.assertFalse(prefix['frozen_key_decodes_all'])
        for panel in prefix['panels'].values():
            self.assertEqual(panel['first_unavailable_position'], panel['fitted_length'])
        full = result['witnesses']['full_fit']
        self.assertEqual(full['fitted_cells'], 1036)
        self.assertTrue(full['frozen_key_decodes_all'])
