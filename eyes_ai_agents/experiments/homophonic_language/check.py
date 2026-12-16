"""Independent scalar Counter-based scoring and frozen-key replay; no fitter imports."""
import hashlib
import json
import math
import random
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
MODES = ('en_space', 'en_letters', 'fi_space', 'fi_letters')
SEED = 2026102705


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class ScalarModel:
    def __init__(self, mode):
        self.alphabet = 'abcdefghijklmnopqrstuvwxyz' + ('äöå' if mode.startswith('fi_') else '')
        if mode.endswith('_space'):
            self.alphabet += ' '
        source = (HERE / 'resources' / (mode[:2] + '.txt')).read_text(encoding='utf-8-sig')
        lines = source.splitlines()
        first = next(i for i, line in enumerate(lines) if line.startswith('*** START OF '))
        last = next(i for i, line in enumerate(lines) if line.startswith('*** END OF '))
        source = unicodedata.normalize('NFC', '\n'.join(lines[first + 1:last])).lower()
        normalized = []
        for character in source:
            if character in self.alphabet and character != ' ':
                normalized.append(character)
            elif mode.endswith('_space') and normalized and normalized[-1] != ' ':
                normalized.append(' ')
        self.text = ''.join(normalized).strip()
        self.normalized_sha256 = hashlib.sha256(self.text.encode('utf-8')).hexdigest()
        training = self.text[:7 * len(self.text) // 10]
        self.counts = [None] + [Counter(training[i:i + width] for i in range(len(training) - width + 1))
                               for width in range(1, 5)]
        self.prefix_totals = {}
        for width in range(2, 5):
            prefix = Counter()
            for word, count in self.counts[width].items():
                prefix[word[:-1]] += count
            self.prefix_totals[width] = prefix
        self.p1 = {letter: (self.counts[1][letter] + 0.5) / (len(training) + 0.5 * len(self.alphabet))
                   for letter in self.alphabet}

    @lru_cache(maxsize=None)
    def conditional(self, gram):
        value = self.p1[gram[-1]]
        for width in range(2, 5):
            tail = gram[-width:]
            value = (self.counts[width][tail] + 20 * value) / (self.prefix_totals[width][tail[:-1]] + 20)
        return math.log(value)

    def score(self, segments):
        count = Counter(''.join(segments))
        length = sum(count.values())
        markov = math.fsum(self.conditional(segment[i:i + 4])
                           for segment in segments for i in range(len(segment) - 3))
        prior = -math.fsum(value * math.log(value / (length * self.p1[letter]))
                           for letter, value in count.items())
        return {'total': markov + prior, 'markov': markov, 'monogram_prior': prior,
                'chars': length, 'windows': sum(max(0, len(segment) - 3) for segment in segments),
                'per_character': (markov + prior) / length}


def same_scores(expected, actual):
    for field in ('total', 'markov', 'monogram_prior', 'per_character'):
        assert math.isclose(expected[field], actual[field], abs_tol=1e-7), (field, expected, actual)
    assert expected['chars'] == actual['chars'] and expected['windows'] == actual['windows']


def verify_fit(fitted, corpus, model):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        assert fitted['status'] == 'UNKNOWN_TIMEOUT'
        return {'status': 'UNKNOWN_TIMEOUT_RETAINED'}
    mapping = fitted['mapping']
    assert len(mapping) == 83 and all(isinstance(x, int) and 0 <= x < len(model.alphabet) for x in mapping)
    assert digest(mapping) == fitted['key_sha256']
    full = {name: ''.join(model.alphabet[mapping[x]] for x in corpus[name]) for name in NAMES}
    training = {name: full[name][:2 * len(full[name]) // 3] for name in NAMES}
    suffix = {name: full[name][2 * len(full[name]) // 3:] for name in NAMES}
    assert full == fitted['frozen_text'] and training == fitted['training_text'] and suffix == fitted['suffix_text']
    train_score, suffix_score = model.score(list(training.values())), model.score(list(suffix.values()))
    same_scores(fitted['training_score'], train_score)
    same_scores(fitted['suffix_score'], suffix_score)
    assert len(fitted['restarts']) == 8
    assert all(row['proposals'] == 250_000 for row in fitted['restarts'])
    assert math.isclose(max(row['score'] for row in fitted['restarts']), train_score['total'], abs_tol=1e-7)
    constants = {}
    for label, sections in (('training', training), ('suffix', suffix)):
        constants[label] = max(model.score([letter * len(section) for section in sections.values()])['total']
                               for letter in model.alphabet)
        assert math.isclose(constants[label], fitted['constant_baselines'][label + '_best'], abs_tol=1e-7)
    # Exact arbitrary-global-renaming invariance, without refitting a random null.
    permutation = random.Random(SEED + 900).sample(range(83), 83)
    remapped_key = [-1] * 83
    for old, new in enumerate(permutation):
        remapped_key[new] = mapping[old]
    assert all(''.join(model.alphabet[remapped_key[permutation[x]]] for x in corpus[name]) == full[name]
               for name in NAMES)
    return {'status': 'FROZEN_DECODE_AND_SCALAR_SCORES_VERIFIED', 'key_sha256': fitted['key_sha256'],
            'train_per_character': train_score['per_character'],
            'suffix_per_character': suffix_score['per_character'],
            'global_renaming_invariance': True,
            'training_constant_margin': train_score['total'] - constants['training'],
            'suffix_constant_margin': suffix_score['total'] - constants['suffix']}


def chunks(values):
    result, offset = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        result[name] = values[offset:offset + length]
        offset += length
    assert offset == 1036
    return result


def regenerate(model, index, seed):
    reserved = model.text[8 * len(model.text) // 10:]
    plain_text = chunks(reserved[3000 * index:3000 * index + 1036])
    plain = {name: [model.alphabet.index(letter) for letter in value] for name, value in plain_text.items()}
    frequencies = Counter(x for name in NAMES for x in plain[name])
    groups = [int(frequencies[x] > 0) for x in range(len(model.alphabet))]
    for sequence in plain.values():
        for left, right in zip(sequence, sequence[1:]):
            if left == right:
                groups[left] = 2
    while sum(groups) < 83:
        choices = [x for x in range(len(groups)) if groups[x] < frequencies[x]]
        best = max(choices, key=lambda x: (frequencies[x] / (groups[x] + 1), -x))
        groups[best] += 1
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    pools, mapping, offset = [], [-1] * 83, 0
    for letter, count in enumerate(groups):
        pools.append(labels[offset:offset + count])
        for label in pools[-1]:
            mapping[label] = letter
        offset += count
    for attempt in range(100):
        cipher = {}
        for name in NAMES:
            encoded = []
            for letter in plain[name]:
                options = [x for x in pools[letter] if not encoded or x != encoded[-1]]
                encoded.append(rng.choice(options))
            cipher[name] = encoded
        if len({x for row in cipher.values() for x in row}) == 83:
            assert not any(x == y for row in cipher.values() for x, y in zip(row, row[1:]))
            return cipher, plain, mapping, attempt + 1
    raise AssertionError('synthetic full-alphabet gate unexpectedly fails')


def control(corpus, seed):
    rng = random.Random(seed)
    fixed = set(corpus['E1'][1:25]) | {66, 5}
    movable = [x for x in range(83) if x not in fixed]
    result = {}
    for name in NAMES:
        mapping = dict(zip(movable, rng.sample(movable, len(movable))))
        result[name] = [mapping.get(x, x) for x in corpus[name]]
    return result


def main():
    target = ROOT / 'results/homophonic_language.json'
    report = json.loads(target.read_text(encoding='utf-8'))
    assert report['run_status'] == 'finished; independent audit pending'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    receipt = json.loads((HERE / 'resources/receipt.json').read_text(encoding='utf-8'))
    audit = {'schema': 'eyes-homophonic-language-independent-audit-v1',
             'result_sha256': file_hash(target), 'checker_sha256': file_hash(Path(__file__)), 'modes': {}}
    for mode_index, mode in enumerate(MODES):
        model = ScalarModel(mode)
        assert model.normalized_sha256 == receipt['modes'][mode]['normalized_sha256']
        info = report['modes'][mode]
        assert model.alphabet == info['alphabet']
        seed = SEED + mode_index * 10_000
        reserved = chunks(model.text[7 * len(model.text) // 10:8 * len(model.text) // 10][:1036])
        truth_score = model.score(list(reserved.values()))
        same_scores(info['sanity']['reserved_text_score'], truth_score)
        for letter, expected in zip(model.alphabet, info['sanity']['constant_scores']):
            scalar = model.score([letter * length for length in LENGTHS])['total']
            assert math.isclose(scalar, expected, abs_tol=1e-7)
        rng = np.random.default_rng(seed)
        unigrams = np.array([model.p1[c] for c in model.alphabet])
        random_segments = [''.join(model.alphabet[x] for x in rng.choice(len(model.alphabet), length, p=unigrams))
                           for length in LENGTHS]
        same_scores(info['sanity']['independent_unigram_score'], model.score(random_segments))
        item = {'objective_sanity_verified': True, 'admitted': info['admitted'], 'recovery': []}
        for index, planted in enumerate(info['recovery']):
            synthetic, plain, mapping, attempts = regenerate(model, index, seed + 100 + index)
            assert digest(synthetic) == planted['synthetic_sha256']
            assert digest(plain) == planted['plaintext_sha256']
            assert mapping == planted['planted_mapping'] and digest(mapping) == planted['planted_key_sha256']
            assert attempts == planted['carrier_attempts']
            verified = verify_fit(planted['fit'], synthetic, model)
            if planted['fit']['status'] == 'HEURISTIC_CANDIDATE':
                key = planted['fit']['mapping']
                counters = {'training': [0, 0], 'suffix': [0, 0]}
                for name in NAMES:
                    for position, glyph in enumerate(synthetic[name]):
                        label = 'training' if position < 2 * len(synthetic[name]) // 3 else 'suffix'
                        counters[label][0] += int(key[glyph] == plain[name][position])
                        counters[label][1] += 1
                accuracy = {name: correct / total for name, (correct, total) in counters.items()}
                assert accuracy == planted['accuracy']
                verified['accuracy'] = accuracy
            verified['gate_passed'] = planted['passed']
            item['recovery'].append(verified)
        if info['admitted']:
            assert len(info['recovery']) == 2 and all(x['passed'] for x in info['recovery'])
            item['real'] = verify_fit(info['real'], corpus, model)
            item['controls'] = []
            assert len(info['controls']) == 8
            for index, fitted in enumerate(info['controls']):
                data = control(corpus, seed + 400 + index)
                assert digest(data) == fitted['corpus_sha256']
                item['controls'].append(verify_fit(fitted, data, model))
        else:
            assert 'real' not in info and 'controls' not in info
            item['gate_failure'] = info.get('gate_failure')
        audit['modes'][mode] = item
        print(mode, 'independent scores/keys/gates verified; admitted=', info['admitted'], flush=True)
    output = ROOT / 'results/homophonic_language_audit.json'
    output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Audit:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
