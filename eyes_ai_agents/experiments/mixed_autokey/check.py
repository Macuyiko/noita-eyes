"""Independent cyclic-wheel/scalar gate audit; imports no optimization code."""
import json
import math
import random
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.check import ScalarModel, same_scores, digest, file_hash, NAMES, LENGTHS, MODES

SEED, OFFSETS = 2026102722, (9000, 11000)
TEMPERATURES = [.5, 1., 2., 4., 8., 16., 32., 64.]


def decode(raw, q):
    order = sorted(range(83), key=q.__getitem__)
    result = {}
    for name in NAMES:
        wheel = deque(order)
        while wheel[0] != 0:
            wheel.rotate(-1)
        codes = []
        for value in raw[name]:
            steps = 0
            while wheel[0] != value:
                wheel.rotate(-1)
                steps += 1
            assert steps < 83
            codes.append(steps)
        result[name] = codes
    return result


def encode(codes, q):
    order = sorted(range(83), key=q.__getitem__)
    result = {}
    for name in NAMES:
        wheel = deque(order)
        while wheel[0] != 0:
            wheel.rotate(-1)
        row = []
        for code in codes[name]:
            wheel.rotate(-code)
            row.append(wheel[0])
        result[name] = row
    return result


def regenerate(model, index, seed):
    band = model.text[7 * len(model.text) // 10:8 * len(model.text) // 10]
    source = band[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(source) == 1036
    plain, at = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = [model.alphabet.index(c) for c in source[at:at + length]]
        at += length
    count = Counter(x for row in plain.values() for x in row)
    groups = [int(count[i] > 0) for i in range(len(model.alphabet))]
    while sum(groups) < 82:
        selected = max((i for i in range(len(groups)) if groups[i] < count[i]),
                       key=lambda i: (count[i] / (groups[i] + 1), -i))
        groups[selected] += 1
    rng = random.Random(seed)
    q = [0, 1] + rng.sample(range(2, 83), 81)
    labels = list(range(1, 83))
    rng.shuffle(labels)
    pools, mapping, at = [], [0] * 83, 0
    for letter, size in enumerate(groups):
        pool = labels[at:at + size]
        pools.append(pool)
        for value in pool:
            mapping[value] = letter
        at += size
    for attempt in range(1, 101):
        codes = {name: [rng.choice(pools[letter]) for letter in plain[name]] for name in NAMES}
        raw = encode(codes, q)
        if set(sum(raw.values(), [])) == set(range(83)) and set(sum(codes.values(), [])) == set(range(1, 83)):
            assert decode(raw, q) == codes
            assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
            return {'status': 'PLANT_READY', 'raw': raw, 'codes': codes, 'plain': plain,
                    'q': q, 'mapping': mapping, 'carrier_attempts': attempt}
    return {'status': 'UNKNOWN_CARRIER', 'carrier_attempts': 100}


def texts(raw, q, mapping, model):
    return {name: ''.join(model.alphabet[mapping[c]] for c in row) for name, row in decode(raw, q).items()}


def split_scores(full, model):
    training = {name: text[:2 * len(text) // 3] for name, text in full.items()}
    suffix = {name: text[2 * len(text) // 3:] for name, text in full.items()}
    return training, suffix, model.score(list(training.values())), model.score(list(suffix.values()))


def verify_key(q, mapping, model):
    assert sorted(q) == list(range(83)) and q[:2] == [0, 1]
    assert len(mapping) == 83 and all(isinstance(x, int) and 0 <= x < len(model.alphabet) for x in mapping)


def verify_fit(fit, raw, model, seed):
    assert fit['seed'] == seed and fit['selection'] == 'highest recomputed training score among8temperature-best keys;ties first'
    completed = fit['completed_rounds']
    assert 0 <= completed <= 2000 and fit['proposals'] == 8 * completed * 1000
    assert fit['status'] == ('HEURISTIC_CANDIDATE' if completed == 2000 else 'UNKNOWN_TIMEOUT')
    assert len(fit['temperature_candidates']) == 8
    for i, record in enumerate(fit['temperature_candidates']):
        assert record['temperature_index'] == i and record['temperature'] == TEMPERATURES[i]
        q, mapping = record['q'], record['mapping']
        verify_key(q, mapping, model)
        assert digest(q) == record['q_sha256'] and digest(mapping) == record['mapping_sha256']
        assert digest({'q': q, 'mapping': mapping}) == record['key_sha256']
        full = texts(raw, q, mapping, model)
        _, _, training, _ = split_scores(full, model)
        same_scores(record['training_score'], training)
        assert record['F_proposals'] + record['q_proposals'] == completed * 1000
        assert 0 <= record['F_accepted'] <= record['F_proposals']
        assert 0 <= record['q_accepted'] <= record['q_proposals']
    expected = [(completed + 1) // 2 if i % 2 == 0 else completed // 2 for i in range(7)]
    assert fit['exchange_attempts'] == expected
    assert len(fit['exchange_accepts']) == 7 and all(0 <= a <= b for a, b in zip(fit['exchange_accepts'], expected))
    selected = max(range(8), key=lambda i: fit['temperature_candidates'][i]['training_score']['total'])
    assert fit['selected_temperature_index'] == selected
    record = fit['temperature_candidates'][selected]
    assert fit['q'] == record['q'] and fit['mapping'] == record['mapping'] and fit['key_sha256'] == record['key_sha256']
    assert fit['training_score'] == record['training_score']
    full = texts(raw, fit['q'], fit['mapping'], model)
    train, suffix, train_score, suffix_score = split_scores(full, model)
    result = {'status': fit['status'], 'key_sha256': fit['key_sha256'], 'rounds': completed,
              'training_per_character': train_score['per_character']}
    if fit['status'] == 'HEURISTIC_CANDIDATE':
        assert fit['frozen_text'] == full and fit['training_text'] == train and fit['suffix_text'] == suffix
        same_scores(fit['suffix_score'], suffix_score)
        for label, parts in (('training', train), ('suffix', suffix)):
            best = max(model.score([c * len(text) for text in parts.values()])['total'] for c in model.alphabet)
            assert math.isclose(fit['constant_baselines'][label + '_best'], best, abs_tol=1e-7)
            result[label + '_constant_margin'] = (train_score if label == 'training' else suffix_score)['total'] - best
        result['suffix_per_character'] = suffix_score['per_character']
    else:
        assert 'suffix_score' not in fit and 'frozen_text' not in fit
    return result


def sanity(stored, model, seed):
    band = model.text[7 * len(model.text) // 10:8 * len(model.text) // 10][:1036]
    segments, at = [], 0
    for length in LENGTHS:
        segments.append(band[at:at + length])
        at += length
    same_scores(stored['reserved_text_score'], model.score(segments))
    constants = [model.score([c * n for n in LENGTHS])['total'] for c in model.alphabet]
    assert len(constants) == len(stored['constant_scores'])
    assert all(math.isclose(a, b, abs_tol=1e-7) for a, b in zip(constants, stored['constant_scores']))
    rng = np.random.default_rng(seed)
    iid = [''.join(model.alphabet[x] for x in rng.choice(len(model.alphabet), n,
                            p=[model.p1[c] for c in model.alphabet])) for n in LENGTHS]
    same_scores(stored['independent_unigram_score'], model.score(iid))
    passed = stored['reserved_text_score']['total'] > max(max(constants), stored['independent_unigram_score']['total'])
    assert passed == stored['passed']
    return passed


def main():
    path = ROOT / 'results/mixed_autokey_gates.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-mixed-autokey-gates-v1' and report['seed'] == SEED
    assert report['stage'] == 'synthetic-only' and report['target_fits'] == report['control_fits'] == 0
    assert report['run_status'] == 'finished;independent gate audit required before target fitting'
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['lengths'] == dict(zip(NAMES, LENGTHS)) and sum(LENGTHS) == 1036
    assert report['budget'] == {'rounds': 2000, 'proposals_per_round_per_replica': 1000, 'replicas': 8,
                                 'temperatures': TEMPERATURES, 'seconds_per_fit': 600}
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    receipt = json.loads((ROOT / 'experiments/homophonic_language/resources/receipt.json').read_text())
    for language, record in receipt['resources'].items():
        assert file_hash(ROOT / 'experiments/homophonic_language/resources' / (language + '.txt')) == record['sha256']
    audit = {'schema': 'eyes-mixed-autokey-independent-gate-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)),
             'scalar_checker_sha256': file_hash(ROOT / 'experiments/homophonic_language/check.py'),
             'target_fits': 0, 'control_fits': 0, 'modes': {},
             'invariance_scope': 'Exact global raw renaming requires fixing reset label0; no global null fits performed.',
             'gauge_note_sha256': file_hash(HERE / 'GAUGE.md')}
    for mode_index, mode in enumerate(MODES):
        model, info = ScalarModel(mode), report['modes'][mode]
        assert info['alphabet'] == model.alphabet and info['normalized_sha256'] == model.normalized_sha256
        assert info['model_sha256'] == receipt['modes'][mode]['model_sha256']
        assert math.isclose(info['map_and_gauge_key_cost_bits'], math.lgamma(82) / math.log(2) + 83 * math.log2(len(model.alphabet)), abs_tol=1e-8)
        band_length = 8 * len(model.text) // 10 - 7 * len(model.text) // 10
        assert info['band_chars'] == band_length and band_length >= max(OFFSETS) + 1036
        seed = SEED + 10000 * mode_index
        passed_sanity = sanity(info['sanity'], model, seed + 50)
        assert len(info['recovery']) == (2 if passed_sanity else 0)
        verified = {'sanity': passed_sanity, 'recovery': []}
        for index, stored in enumerate(info['recovery']):
            planted = regenerate(model, index, seed + 100 + index)
            if planted['status'] == 'UNKNOWN_CARRIER':
                assert stored == dict(planted, passed=False)
                verified['recovery'].append(dict(stored))
                continue
            assert stored['plant_seed'] == seed + 100 + index and stored['fit_seed'] == seed + 200 + index
            assert stored['band_offset'] == OFFSETS[index] and stored['carrier_attempts'] == planted['carrier_attempts']
            for field, key in (('raw_sha256', 'raw'), ('codes_sha256', 'codes'), ('plaintext_sha256', 'plain')):
                assert stored[field] == digest(planted[key])
            assert stored['planted_q'] == planted['q'] and stored['planted_mapping'] == planted['mapping']
            assert stored['planted_key_sha256'] == digest({'q': planted['q'], 'mapping': planted['mapping']})
            fit = stored['fit']
            result = verify_fit(fit, planted['raw'], model, seed + 200 + index)
            accuracy = {'training': 0., 'suffix': 0.}
            if fit['status'] == 'HEURISTIC_CANDIDATE':
                for split in ('training', 'suffix'):
                    total = good = 0
                    for name in NAMES:
                        cut = len(planted['raw'][name]) * 2 // 3
                        positions = range(cut) if split == 'training' else range(cut, len(planted['raw'][name]))
                        for position in positions:
                            good += fit['frozen_text'][name][position] == model.alphabet[planted['plain'][name][position]]
                            total += 1
                    accuracy[split] = good / total
            assert accuracy == stored['accuracy']
            passed = fit['status'] == 'HEURISTIC_CANDIDATE' and min(accuracy.values()) >= .9
            passed = passed and result['training_constant_margin'] > 0 and result['suffix_constant_margin'] > 0
            assert passed == stored['passed']
            oracle_full = texts(planted['raw'], planted['q'], planted['mapping'], model)
            assert all(oracle_full[name] == ''.join(model.alphabet[x] for x in planted['plain'][name]) for name in NAMES)
            permutation = [0] + random.Random(SEED + 2000 + 100 * mode_index + index).sample(range(1, 83), 82)
            inverse = [permutation.index(i) for i in range(83)]
            original_scale = planted['q'][inverse[1]]
            scale = pow(original_scale, -1, 83)
            renamed_q = [(scale * planted['q'][inverse[i]]) % 83 for i in range(83)]
            renamed_F = [planted['mapping'][(original_scale * i) % 83] for i in range(83)]
            renamed_raw = {name: [permutation[x] for x in planted['raw'][name]] for name in NAMES}
            verify_key(renamed_q, renamed_F, model)
            assert texts(renamed_raw, renamed_q, renamed_F, model) == oracle_full
            _, _, train, suffix = split_scores(oracle_full, model)
            same_scores(stored['oracle_no_refit']['training_score'], train)
            same_scores(stored['oracle_no_refit']['suffix_score'], suffix)
            result.update(accuracy=accuracy, passed=passed,
                          oracle_training_margin=train['total'] - fit['training_score']['total'])
            if 'suffix_score' in fit:
                result['oracle_suffix_margin'] = suffix['total'] - fit['suffix_score']['total']
            verified['recovery'].append(result)
        admitted = passed_sanity and len(verified['recovery']) == 2 and all(x['passed'] for x in verified['recovery'])
        assert admitted == info['gates_passed']
        verified['admitted'] = admitted
        audit['modes'][mode] = verified
        print(mode, 'independent temperature-key/coordinate/scalar/gate audit; admitted=', admitted, flush=True)
    output = ROOT / 'results/mixed_autokey_gates_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('Audit SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
