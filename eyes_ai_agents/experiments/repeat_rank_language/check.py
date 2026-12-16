"""Scalar Counter/actual-card independent audit; no optimizer imports."""
import hashlib
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
MODES = ('en_space', 'en_letters', 'fi_space', 'fi_letters')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class ScalarLanguage:
    def __init__(self, mode):
        self.alphabet = 'abcdefghijklmnopqrstuvwxyz' + ('äöå' if mode.startswith('fi') else '') + (' ' if mode.endswith('space') else '')
        self.size = len(self.alphabet)
        text = (ROOT / 'experiments/homophonic_language/resources' / (mode[:2] + '.txt')).read_text(encoding='utf-8-sig')
        start = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.MULTILINE)
        end = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.MULTILINE)
        body = unicodedata.normalize('NFC', text[start.end():end.start()]).lower()
        if mode.endswith('space'):
            body = re.sub(' +', ' ', ''.join(c if c in self.alphabet[:-1] else ' ' for c in body)).strip()
        else:
            body = ''.join(c for c in body if c in self.alphabet)
        self.values = [self.alphabet.index(c) for c in body]
        self.normalized_sha256 = hashlib.sha256(body.encode('utf-8')).hexdigest()
        train = self.values[:7 * len(self.values) // 10]
        counts = Counter(train)
        self.probabilities = [(counts[i] + 0.5) / (len(train) + 0.5 * self.size) for i in range(self.size)]
        full = Counter(tuple(train[i:i + 4]) for i in range(len(train) - 3))
        self.total = sum(full.values())
        self.marginals = {}
        for mask in range(16):
            axes = [i for i in range(4) if not (mask & (1 << i))]
            marginal = Counter()
            for gram, count in full.items():
                marginal[tuple(gram[i] for i in axes)] += count
            self.marginals[mask] = marginal

    def quad(self, letters):
        mask = sum(1 << i for i, letter in enumerate(letters) if letter == self.size)
        known = tuple(letter for letter in letters if letter != self.size)
        count = self.marginals[mask][known]
        prior = math.prod(self.probabilities[letter] for letter in known)
        return math.log((count + 20 * prior) / (self.total + 20))

    def score(self, segments, mapping):
        quad, counts, length, windows = 0.0, Counter(), 0, 0
        for segment in segments:
            decoded = [mapping[rank] for rank in segment]
            for letter in decoded:
                if letter != self.size:
                    counts[letter] += 1
                    length += 1
            for offset in range(len(decoded) - 3):
                quad += self.quad(decoded[offset:offset + 4])
                windows += 1
        prior = -sum(count * math.log(count / (length * self.probabilities[letter])) for letter, count in counts.items())
        return {'total': quad + prior, 'marginal_quadgrams': quad, 'known_monogram_prior': prior,
                'known_characters': length, 'windows': windows}


def plant(language, lengths, index, seed):
    reserve = language.values[8 * len(language.values) // 10:]
    text = reserve[18000 + 3000 * index:18000 + 3000 * index + 1036]
    assert len(text) == 1036
    plain, offset = {}, 0
    for name in NAMES:
        plain[name] = text[offset:offset + lengths[name]]
        offset += lengths[name]
    frequency = Counter(text)
    sizes = [int(frequency[i] > 0) for i in range(language.size)]
    while sum(sizes) < 82:
        choices = [i for i in range(language.size) if sizes[i] < frequency[i]]
        chosen = max(choices, key=lambda i: (frequency[i] / (sizes[i] + 1), -i))
        sizes[chosen] += 1
    rng = random.Random(seed)
    ranks = list(range(1, 83))
    rng.shuffle(ranks)
    mapping, pools, offset = [0] * 83, [], 0
    for letter, count in enumerate(sizes):
        group = ranks[offset:offset + count]
        pools.append(group)
        for rank in group:
            mapping[rank] = letter
        offset += count
    initial = rng.sample(range(83), 83)
    for attempt in range(1, 101):
        coded = {name: [rng.choice(pools[letter]) for letter in plain[name]] for name in NAMES}
        raw = {}
        for name in NAMES:
            deck, output = initial.copy(), []
            for rank in coded[name]:
                card = deck[rank]
                deck = [card] + deck[:rank] + deck[rank + 1:]
                output.append(card)
            raw[name] = output
        if len({rank for seq in coded.values() for rank in seq}) == 82 and len({card for seq in raw.values() for card in seq}) == 83:
            return raw, coded, plain, {'initial_deck': initial, 'mapping': mapping}, attempt
    raise AssertionError('100 carrier attempts exceeded')


def actual_repeat_codes(raw, initial):
    masked = {}
    for name in NAMES:
        deck, seen, codes = list(initial), set(), []
        for card in raw[name]:
            rank = deck.index(card)
            codes.append(rank if card in seen else 0)
            deck.remove(card)
            deck.insert(0, card)
            seen.add(card)
        masked[name] = codes
    return masked


def partitions(coded):
    return ([coded[name][:2 * len(coded[name]) // 3] for name in NAMES],
            [coded[name][2 * len(coded[name]) // 3:] for name in NAMES])


def close_scores(left, right):
    assert set(left) == set(right)
    for key in left:
        assert math.isclose(left[key], right[key], abs_tol=1e-6), (key, left[key], right[key])


def main():
    path = ROOT / 'results/repeat_rank_language.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['seed'] == 2026102712
    assert report['budget'] == {'restarts': 8, 'proposals_per_restart': 250000, 'seconds_per_fit': 600}
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())
    assert corpus['schema'] == 'eyes-full-ciphertext-v1'
    lengths = {name: len(corpus['full'][name]) for name in NAMES}
    assert lengths == report['lengths'] and sum(lengths.values()) == 1036
    gates, total_fits = {}, 0
    for mode_index, mode in enumerate(MODES):
        language, info = ScalarLanguage(mode), report['modes'][mode]
        assert language.alphabet == info['alphabet'] and 'real' not in info and 'controls' not in info
        gates[mode] = []
        assert len(info['recoveries']) == 2
        for index, stored in enumerate(info['recoveries']):
            seed = report['seed'] + 10000 * mode_index + 100 + index
            raw, coded, plain, key, attempts = plant(language, lengths, index, seed)
            assert stored['seed'] == seed and stored['fit_seed'] == seed + 1000
            assert stored['resource_reserved_offset'] == 18000 + 3000 * index
            assert key == stored['planted_key'] and digest(key) == stored['planted_key_sha256']
            assert digest(raw) == stored['raw_sha256'] and digest(coded) == stored['ranks_sha256']
            assert digest(plain) == stored['plaintext_sha256'] and attempts == stored['carrier_attempts']
            masked = actual_repeat_codes(raw, key['initial_deck'])
            assert digest(masked) == stored['masked_ranks_sha256']
            assert actual_repeat_codes(raw, list(reversed(key['initial_deck']))) == masked
            train, test = partitions(masked)
            fitted = stored['fit']
            if fitted['status'] == 'UNKNOWN_TIMEOUT':
                assert not stored['passed']
                gates[mode].append(False)
                continue
            assert fitted['status'] == 'HEURISTIC_CANDIDATE' and len(fitted['restarts']) == 8
            mapping = fitted['mapping']
            assert len(mapping) == 83 and mapping[0] == language.size
            assert digest(mapping) == fitted['mapping_sha256']
            assert all(0 <= x < language.size for x in mapping[1:])
            best_score = -math.inf
            best_mapping = None
            for restart, entry in enumerate(fitted['restarts']):
                assert entry['seed'] == seed + 1000 + restart and entry['proposals'] == 250000
                assert digest(entry['mapping']) == entry['mapping_sha256']
                scalar = language.score(train, entry['mapping'])
                assert math.isclose(scalar['total'], entry['score'], abs_tol=1e-6)
                if scalar['total'] > best_score:
                    best_score, best_mapping = scalar['total'], entry['mapping']
            assert best_mapping == mapping
            close_scores(language.score(train, mapping), fitted['training_score'])
            scores = {'training': language.score(train, mapping), 'suffix': language.score(test, mapping)}
            for split, segments in (('training', train), ('suffix', test)):
                close_scores(scores[split], stored['scores'][split])
                baseline = max(language.score(segments, [language.size] + [letter] * 82)['total']
                               for letter in range(language.size))
                assert math.isclose(baseline, stored['best_constant_scores'][split], abs_tol=1e-6)
                total = good = all_cells = 0
                for name in NAMES:
                    cut = 2 * len(masked[name]) // 3
                    interval = range(cut) if split == 'training' else range(cut, len(masked[name]))
                    for position in interval:
                        all_cells += 1
                        if masked[name][position]:
                            total += 1
                            good += mapping[masked[name][position]] == plain[name][position]
                assert stored['coverage'][split] == {'known': total, 'total': all_cells}
                assert good / total == stored['accuracy_at_repeats'][split]
            texts = {name: ''.join(language.alphabet[mapping[rank]] if rank else '?' for rank in masked[name]) for name in NAMES}
            assert texts == stored['frozen_masked_text']
            passed = (min(stored['accuracy_at_repeats'].values()) >= .9 and
                      all(scores[split]['total'] > stored['best_constant_scores'][split] for split in scores))
            assert passed == stored['passed']
            gates[mode].append(passed)
            total_fits += 1
        assert all(gates[mode]) == info['both_repeat_gates_passed']
        print(mode, 'repeat recovery gates', gates[mode], flush=True)
    audit = {'schema': 'eyes-repeat-rank-scalar-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'complete_planted_fits': total_fits,
             'gates': gates, 'target_fits_present': False,
             'scope': 'Synthetic masked map recovery only, not Noita plaintext or full-key validation.'}
    output = ROOT / 'results/repeat_rank_language_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent scalar scores, actual decks, masks, budget and frozen gate decisions')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
