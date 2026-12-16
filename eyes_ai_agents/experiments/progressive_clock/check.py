"""Independent explicit-wheel progressive codec, carrier and scalar-score audit."""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.check import ScalarModel, verify_fit, same_scores, digest, file_hash, NAMES, LENGTHS, MODES

SEED = 2026102720
OFFSETS = (24000, 25200)


def wheel_decode(raw):
    result = {}
    for name in NAMES:
        wheel, row = list(range(83)), []
        for value in raw[name]:
            row.append(wheel.index(value))
            wheel = wheel[1:] + wheel[:1]
        result[name] = row
    return result


def wheel_encode(codes):
    result = {}
    for name in NAMES:
        wheel, row = list(range(83)), []
        for code in codes[name]:
            row.append(wheel[code])
            wheel = wheel[1:] + wheel[:1]
        result[name] = row
    return result


def plain_passage(model, index):
    reserved = model.text[len(model.text) * 8 // 10:]
    passage = reserved[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(passage) == 1036
    result, at = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        result[name] = [model.alphabet.index(c) for c in passage[at:at + length]]
        at += length
    assert at == 1036
    return result


def regenerate(model, index, seed):
    plain = plain_passage(model, index)
    count = Counter(x for name in NAMES for x in plain[name])
    groups = [int(count[i] > 0) for i in range(len(model.alphabet))]
    for row in plain.values():
        for a, b in zip(row, row[1:]):
            if a == b:
                groups[a] = 2
    while sum(groups) < 83:
        eligible = [i for i in range(len(groups)) if groups[i] < count[i]]
        chosen = max(eligible, key=lambda i: (count[i] / (groups[i] + 1), -i))
        groups[chosen] += 1
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    mapping, pools, at = [-1] * 83, [], 0
    for letter, number in enumerate(groups):
        pool = labels[at:at + number]
        pools.append(pool)
        for label in pool:
            mapping[label] = letter
        at += number
    failures = 0
    for attempt in range(1, 101):
        raw, codes, failed = {}, {}, False
        for name in NAMES:
            wheel, row, selected = list(range(83)), [], []
            for letter in plain[name]:
                eligible = [label for label in pools[letter] if not row or wheel[label] != row[-1]]
                if not eligible:
                    failures += 1
                    failed = True
                    break
                label = rng.choice(eligible)
                selected.append(label)
                row.append(wheel[label])
                wheel = wheel[1:] + wheel[:1]
            if failed:
                break
            raw[name], codes[name] = row, selected
        if not failed and set(sum(raw.values(), [])) == set(range(83)) and set(sum(codes.values(), [])) == set(range(83)):
            assert wheel_decode(raw) == codes and wheel_encode(codes) == raw
            assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
            return {'status': 'PLANT_READY', 'raw': raw, 'codes': codes, 'plain': plain,
                    'mapping': mapping, 'carrier_attempts': attempt, 'singleton_failures': failures}
    return {'status': 'UNKNOWN_CARRIER', 'carrier_attempts': 100, 'singleton_failures': failures}


def conditional_info(corpus, raw, permutation):
    assert sorted(permutation) == list(range(83))
    assert set(sum(raw.values(), [])) == set(range(83))
    for name in NAMES:
        assert len(corpus[name]) == len(raw[name])
        assert all(permutation[a] == b for a, b in zip(corpus[name], raw[name]))
        assert Counter(raw[name]) == Counter(permutation[x] for x in corpus[name])
        assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
    before, after = wheel_decode(corpus), wheel_decode(raw)
    images = defaultdict(set)
    for name in NAMES:
        for a, b in zip(before[name], after[name]):
            images[a].add(b)
    inconsistent = sum(len(values) != 1 for values in images.values())
    # Complete observed code alphabet makes consistency sufficient for a global
    # permutation here only if the distinct images are also all different.
    global_equivalent = inconsistent == 0 and len({next(iter(v)) for v in images.values()}) == len(images)
    return {'changed_code_cells': sum(a != b for name in NAMES for a, b in zip(before[name], after[name])),
            'inconsistent_code_labels': inconsistent, 'global_code_renaming_equivalent': global_equivalent}


def check_sanity(stored, model, seed):
    reserved = model.text[len(model.text) * 7 // 10:len(model.text) * 8 // 10][:1036]
    true, at = [], 0
    for length in LENGTHS:
        true.append(reserved[at:at + length])
        at += length
    same_scores(stored['reserved_text_score'], model.score(true))
    constants = [model.score([letter * length for length in LENGTHS])['total'] for letter in model.alphabet]
    assert all(math.isclose(a, b, abs_tol=1e-7) for a, b in zip(constants, stored['constant_scores']))
    import numpy as np
    rng = np.random.default_rng(seed)
    iid = [''.join(model.alphabet[x] for x in rng.choice(len(model.alphabet), length,
                            p=[model.p1[c] for c in model.alphabet])) for length in LENGTHS]
    same_scores(stored['independent_unigram_score'], model.score(iid))
    passed = stored['reserved_text_score']['total'] > max(max(constants), stored['independent_unigram_score']['total'])
    assert stored['passed'] == passed
    return passed


def audit_fit(stored, codes, model, seed):
    if stored['status'] == 'UNKNOWN_TIMEOUT':
        records = stored['completed_restarts']
        assert len(records) < 8
    else:
        assert stored['status'] == 'HEURISTIC_CANDIDATE'
        assert stored['restart_selection'] == 'highest training objective only'
        records = stored['restarts']
        present = {x for name in NAMES for x in codes[name][:len(codes[name]) * 2 // 3]}
        assert stored['glyphs_absent_from_training'] == sorted(set(range(83)) - present)
    assert [record['seed'] for record in records] == list(range(seed, seed + len(records)))
    assert all(record['proposals'] == 250000 and 0 <= record['accepted'] <= 250000 for record in records)
    return verify_fit(stored, codes, model)


def main():
    path = ROOT / 'results/progressive_clock.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-progressive-clock-v1' and report['seed'] == SEED
    assert report['run_status'] == 'finished;independent audit pending'
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['recipe'] == 'F((ciphertext_i-i)mod83);panel_reset=0;step=+1;all_first_symbols_included'
    assert report['budget'] == {'restarts': 8, 'proposals_per_restart': 250000, 'seconds_per_fit': 600}
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert report['lengths'] == dict(zip(NAMES, LENGTHS))
    receipt = json.loads((ROOT / 'experiments/homophonic_language/resources/receipt.json').read_text())
    for language, record in receipt['resources'].items():
        assert file_hash(ROOT / 'experiments/homophonic_language/resources' / (language + '.txt')) == record['sha256']
    target_codes = wheel_decode(corpus)
    assert digest(target_codes) == report['target_codes_sha256'] and wheel_encode(target_codes) == corpus
    controls = []
    assert len(report['controls']) == 16 and report['control_gate_passed']
    for index, stored in enumerate(report['controls']):
        permutation = random.Random(SEED + 400 + index).sample(range(83), 83)
        raw = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        info = conditional_info(corpus, raw, permutation)
        expected = dict(info, index=index, raw_sha256=digest(raw), permutation_sha256=digest(permutation),
                        codes_sha256=digest(wheel_decode(raw)))
        assert stored == expected and info['changed_code_cells'] > 0 and not info['global_code_renaming_equivalent']
        controls.append(raw)
    audit = {'schema': 'eyes-progressive-clock-independent-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)),
             'scalar_checker_sha256': file_hash(ROOT / 'experiments/homophonic_language/check.py'),
             'modes': {}, 'scope': 'Fixed-clock experiment verification,not a historical solution.'}
    for mode_index, mode in enumerate(MODES):
        model, info = ScalarModel(mode), report['modes'][mode]
        assert model.alphabet == info['alphabet'] and model.normalized_sha256 == info['normalized_sha256']
        assert info['model_sha256'] == receipt['modes'][mode]['model_sha256']
        assert math.isclose(info['map_cost_bits'], 83 * math.log2(len(model.alphabet)), abs_tol=1e-10)
        preflight = {'reserved_chars': len(model.text) - len(model.text) * 8 // 10,
                     'offsets': list(OFFSETS), 'both_full_length': True}
        assert report['preflight'][mode] == preflight
        for index in range(2):
            plain_passage(model, index)
        seed = SEED + 10000 * mode_index
        sanity_passed = check_sanity(info['sanity'], model, seed + 200)
        verified = {'sanity_passed': sanity_passed, 'recovery': [], 'admitted': info['admitted']}
        assert len(info['recovery']) == (2 if sanity_passed else 0)
        for index, stored in enumerate(info['recovery']):
            planted = regenerate(model, index, seed + 100 + index)
            if planted['status'] == 'UNKNOWN_CARRIER':
                assert stored == dict(planted, passed=False)
                verified['recovery'].append(dict(stored))
                continue
            assert stored['status'] == 'PLANT_FITTED' and stored['seed'] == seed + 100 + index
            assert stored['reserved_offset'] == OFFSETS[index]
            assert stored['carrier_attempts'] == planted['carrier_attempts'] and stored['singleton_failures'] == planted['singleton_failures']
            for field, key in (('raw_sha256', 'raw'), ('codes_sha256', 'codes'), ('plaintext_sha256', 'plain')):
                assert stored[field] == digest(planted[key])
            assert stored['planted_mapping'] == planted['mapping'] and stored['planted_key_sha256'] == digest(planted['mapping'])
            fit = stored['fit']
            result = audit_fit(fit, planted['codes'], model, seed + 100 + index)
            accuracy = {'training': 0.0, 'suffix': 0.0}
            if fit['status'] == 'HEURISTIC_CANDIDATE':
                for split in ('training', 'suffix'):
                    good = total = 0
                    for name in NAMES:
                        cut = len(planted['codes'][name]) * 2 // 3
                        positions = range(cut) if split == 'training' else range(cut, len(planted['codes'][name]))
                        for position in positions:
                            total += 1
                            good += fit['mapping'][planted['codes'][name][position]] == planted['plain'][name][position]
                    accuracy[split] = good / total
            assert accuracy == stored['accuracy']
            passed = (fit['status'] == 'HEURISTIC_CANDIDATE' and min(accuracy.values()) >= .9 and
                      result['training_constant_margin'] > 0 and result['suffix_constant_margin'] > 0)
            assert passed == stored['passed']
            verified['recovery'].append(dict(result, accuracy=accuracy, passed=passed))
        admitted = sanity_passed and len(verified['recovery']) == 2 and all(row['passed'] for row in verified['recovery'])
        assert admitted == info['admitted']
        if admitted:
            verified['real'] = audit_fit(info['real'], target_codes, model, seed + 300)
            assert len(info['control_fits']) == 16
            verified['controls'] = []
            for index, stored in enumerate(info['control_fits']):
                assert stored['index'] == index and stored['raw_sha256'] == digest(controls[index])
                codes = wheel_decode(controls[index])
                assert stored['codes_sha256'] == digest(codes)
                verified['controls'].append(audit_fit(stored, codes, model, seed + 500 + index))
            if info['real']['status'] == 'HEURISTIC_CANDIDATE' and all(row['status'] == 'HEURISTIC_CANDIDATE' for row in info['control_fits']):
                rank = sum(row['suffix_score']['total'] < info['real']['suffix_score']['total'] for row in info['control_fits'])
                assert info['real_strictly_beats_controls'] == rank
                verified['real_strictly_beats_controls'] = rank
            else:
                assert 'real_strictly_beats_controls' not in info and info['comparison_status'].startswith('UNKNOWN_TIMEOUT')
        else:
            assert 'real' not in info and 'control_fits' not in info
        audit['modes'][mode] = verified
        print(mode, 'independent wheel/source/carrier/score/key/seed/control audit passes; admitted=', admitted, flush=True)
    output = ROOT / 'results/progressive_clock_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('Audit SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
