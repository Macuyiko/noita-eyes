"""Independent actual-deck/Counter-score audit; imports no optimizer code."""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.check import (
    ScalarModel, MODES, NAMES, LENGTHS, digest, file_hash, same_scores, control,
)

SEED = 2026102707


def codes_from_cards(corpus, initial, back=False):
    result = {}
    for name in NAMES:
        deck, row = list(initial), []
        for card in corpus[name]:
            rank = deck.index(card)
            row.append(rank)
            deck.pop(rank)
            if back:
                deck.append(card)
            else:
                deck.insert(0, card)
        result[name] = row
    return result


def cards_from_codes(codes, initial):
    result = {}
    for name in NAMES:
        deck, row = list(initial), []
        for rank in codes[name]:
            card = deck[rank]
            row.append(card)
            deck.remove(card)
            deck.insert(0, card)
        result[name] = row
    return result


def verify_fit(fitted, corpus, model):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        assert fitted['status'] == 'UNKNOWN_TIMEOUT'
        return {'status': 'UNKNOWN_TIMEOUT_RETAINED'}
    initial, mapping = fitted['initial_deck'], fitted['mapping']
    assert sorted(initial) == list(range(83)) and len(mapping) == 83
    assert all(isinstance(x, int) and 0 <= x < len(model.alphabet) for x in mapping)
    key = {'initial_deck': initial, 'mapping': mapping}
    assert digest(key) == fitted['key_sha256'] and digest(mapping) == fitted['mapping_sha256']
    coded = codes_from_cards(corpus, initial)
    assert digest(coded) == fitted['derived_codes_sha256']
    assert cards_from_codes(coded, initial) == corpus
    text = {name: ''.join(model.alphabet[mapping[x]] for x in coded[name]) for name in NAMES}
    training = {name: text[name][:2 * len(text[name]) // 3] for name in NAMES}
    suffix = {name: text[name][2 * len(text[name]) // 3:] for name in NAMES}
    assert text == fitted['frozen_text'] and training == fitted['training_text'] and suffix == fitted['suffix_text']
    train_score, suffix_score = model.score(list(training.values())), model.score(list(suffix.values()))
    same_scores(fitted['training_score'], train_score)
    same_scores(fitted['suffix_score'], suffix_score)
    assert len(fitted['restarts']) == 16
    assert all(x['proposals'] == 1_000_000 for x in fitted['restarts'])
    assert fitted['restarts'][0]['initialization'] == 'numeric'
    assert all(x['initialization'] == 'random' for x in fitted['restarts'][1:])
    assert math.isclose(max(x['score'] for x in fitted['restarts']), train_score['total'], abs_tol=1e-7)
    constants = {}
    for label, sections in (('training', training), ('suffix', suffix)):
        constants[label] = max(model.score([letter * len(section) for section in sections.values()])['total']
                               for letter in model.alphabet)
        assert math.isclose(constants[label], fitted['constant_baselines'][label + '_best'], abs_tol=1e-7)
    # Symmetries of the conditional arbitrary-key model, not independent nulls.
    rho = random.Random(SEED + 900).sample(range(83), 83)
    renamed = {name: [rho[x] for x in corpus[name]] for name in NAMES}
    assert codes_from_cards(renamed, [rho[x] for x in initial]) == coded
    back = codes_from_cards(corpus, initial[::-1], back=True)
    assert all(back[name] == [82 - x for x in coded[name]] for name in NAMES)
    return {'status': 'FROZEN_KEY_CODES_SCALAR_SCORES_VERIFIED', 'key_sha256': fitted['key_sha256'],
        'train_per_character': train_score['per_character'], 'suffix_per_character': suffix_score['per_character'],
        'training_constant_margin': train_score['total'] - constants['training'],
        'suffix_constant_margin': suffix_score['total'] - constants['suffix'],
        'global_card_renaming_invariance': True, 'endpoint_reversal_equivalence': True}


def regenerate(model, index, seed):
    reserved = model.text[8 * len(model.text) // 10:]
    text = reserved[12000 + 3000 * index:12000 + 3000 * index + 1036]
    plain, offset = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = [model.alphabet.index(c) for c in text[offset:offset + length]]
        offset += length
    frequencies = Counter(x for row in plain.values() for x in row)
    groups = [int(frequencies[x] > 0) for x in range(len(model.alphabet))]
    while sum(groups) < 82:
        choices = [x for x in range(len(groups)) if groups[x] < frequencies[x]]
        chosen = max(choices, key=lambda x: (frequencies[x] / (groups[x] + 1), -x))
        groups[chosen] += 1
    rng = random.Random(seed)
    labels = list(range(1, 83))
    rng.shuffle(labels)
    pools, mapping, offset = [], [0] * 83, 0
    for letter, count in enumerate(groups):
        pool = labels[offset:offset + count]
        pools.append(pool)
        for rank in pool:
            mapping[rank] = letter
        offset += count
    initial = rng.sample(range(83), 83)
    for attempt in range(100):
        coded = {name: [rng.choice(pools[letter]) for letter in plain[name]] for name in NAMES}
        raw = cards_from_codes(coded, initial)
        if len({x for row in coded.values() for x in row}) == 82 and len({x for row in raw.values() for x in row}) == 83:
            assert codes_from_cards(raw, initial) == coded
            assert not any(a == b for row in raw.values() for a, b in zip(row, row[1:]))
            return raw, coded, plain, {'initial_deck': initial, 'mapping': mapping}, attempt + 1
    raise AssertionError('unexpected synthetic full-alphabet failure')


def main():
    target = ROOT / 'results/keyed_rank.json'
    report = json.loads(target.read_text(encoding='utf-8'))
    assert report['run_status'] == 'finished; independent audit pending'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    audit = {'schema': 'eyes-keyed-rank-independent-audit-v1',
             'result_sha256': file_hash(target), 'checker_sha256': file_hash(Path(__file__)),
             'imported_scalar_checker_sha256': file_hash(ROOT / 'experiments/homophonic_language/check.py'),
             'modes': {}}
    for mode_index, mode in enumerate(MODES):
        model = ScalarModel(mode)
        info = report['modes'][mode]
        assert model.alphabet == info['alphabet']
        seed = SEED + 10_000 * mode_index
        reserve = model.text[7 * len(model.text) // 10:8 * len(model.text) // 10][:1036]
        segments, offset = [], 0
        for length in LENGTHS:
            segments.append(reserve[offset:offset + length])
            offset += length
        same_scores(info['sanity']['reserved_text_score'], model.score(segments))
        for letter, expected in zip(model.alphabet, info['sanity']['constant_scores']):
            assert abs(model.score([letter * length for length in LENGTHS])['total'] - expected) < 1e-7
        rng = np.random.default_rng(seed)
        p1 = np.array([model.p1[letter] for letter in model.alphabet])
        random_segments = [''.join(model.alphabet[x] for x in rng.choice(len(model.alphabet), length, p=p1))
                           for length in LENGTHS]
        same_scores(info['sanity']['independent_unigram_score'], model.score(random_segments))
        assert info['sanity']['passed']
        item = {'admitted': info['admitted'], 'recovery': []}
        for index, planted in enumerate(info['recovery']):
            synthetic, coded, plain, key, attempts = regenerate(model, index, seed + 100 + index)
            assert digest(synthetic) == planted['raw_synthetic_sha256']
            assert digest(coded) == planted['coded_synthetic_sha256']
            assert digest(plain) == planted['plaintext_sha256']
            assert key == planted['planted_key'] and digest(key) == planted['planted_key_sha256']
            assert attempts == planted['carrier_attempts']
            assert all([key['mapping'][x] for x in coded[name]] == plain[name] for name in NAMES)
            verified = verify_fit(planted['fit'], synthetic, model)
            if planted['fit']['status'] == 'HEURISTIC_CANDIDATE':
                selected_codes = codes_from_cards(synthetic, planted['fit']['initial_deck'])
                mapping = planted['fit']['mapping']
                counters = {'training': [0, 0], 'suffix': [0, 0]}
                by_occurrence = {'first': [0, 0], 'repeat': [0, 0]}
                true_F_with_selected_Q = {'first': [0, 0], 'repeat': [0, 0]}
                selected_F_with_true_Q = {'first': [0, 0], 'repeat': [0, 0]}
                for name in NAMES:
                    seen = set()
                    for position, rank in enumerate(selected_codes[name]):
                        label = 'training' if position < 2 * len(selected_codes[name]) // 3 else 'suffix'
                        counters[label][0] += int(mapping[rank] == plain[name][position])
                        counters[label][1] += 1
                        occurrence = 'repeat' if synthetic[name][position] in seen else 'first'
                        seen.add(synthetic[name][position])
                        by_occurrence[occurrence][0] += int(mapping[rank] == plain[name][position])
                        by_occurrence[occurrence][1] += 1
                        true_F_with_selected_Q[occurrence][0] += int(key['mapping'][rank] == plain[name][position])
                        true_F_with_selected_Q[occurrence][1] += 1
                        selected_F_with_true_Q[occurrence][0] += int(mapping[coded[name][position]] == plain[name][position])
                        selected_F_with_true_Q[occurrence][1] += 1
                accuracy = {name: correct / total for name, (correct, total) in counters.items()}
                assert accuracy == planted['accuracy']
                verified['accuracy'] = accuracy
                verified['frozen_failure_diagnostics_no_refit'] = {
                    'selected_key': {name: {'correct': n, 'cells': total, 'accuracy': n / total}
                                     for name, (n, total) in by_occurrence.items()},
                    'true_F_with_selected_Q': {name: n / total for name, (n, total) in true_F_with_selected_Q.items()},
                    'selected_F_with_true_Q': {name: n / total for name, (n, total) in selected_F_with_true_Q.items()},
                    'interpretation': 'Diagnostic oracle substitutions only; no fitting, prediction or initial-key uniqueness claim.'}
                expected_pass = (min(accuracy.values()) >= 0.90 and verified['training_constant_margin'] > 0
                                 and verified['suffix_constant_margin'] > 0)
                assert expected_pass == planted['passed']
            else:
                assert not planted['passed']
            verified['gate_passed'] = planted['passed']
            item['recovery'].append(verified)
        if info['admitted']:
            assert len(info['recovery']) == 2 and all(x['passed'] for x in info['recovery'])
            item['real'] = verify_fit(info['real'], corpus, model)
            item['controls'] = []
            assert len(info['controls']) == 8
            for index, fitted in enumerate(info['controls']):
                data = control(corpus, SEED + 400 + index)
                assert digest(data) == fitted['raw_corpus_sha256']
                item['controls'].append(verify_fit(fitted, data, model))
        else:
            assert 'real' not in info and 'controls' not in info
            item['gate_failure'] = info.get('gate_failure')
        audit['modes'][mode] = item
        print(mode, 'independent joint-key/scalar/gate audit verified; admitted=', info['admitted'], flush=True)
    output = ROOT / 'results/keyed_rank_audit.json'
    output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Audit:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
