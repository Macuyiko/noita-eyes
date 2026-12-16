"""Independent glyph-to-position updates and scalar frozen-key audit."""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.check import ScalarModel, digest, file_hash, NAMES, LENGTHS, MODES
from experiments.progressive_clock.check import audit_fit, check_sanity

SEED, OFFSETS = 2026102727, (16500, 19500)


def update_positions(positions, shift, extracted):
    n = len(positions)
    result = []
    for position in positions:
        rotated = (position - shift) % n
        if rotated == extracted:
            result.append(n // 2)
        elif extracted < rotated <= n // 2:
            result.append(rotated - 1)
        else:
            result.append(rotated)
    assert sorted(result) == list(range(n))
    return result


def position_codec(values, encode=False, left=None, right=None):
    left = list(range(83)) if left is None else list(left)
    right = list(range(83)) if right is None else list(right)
    n = len(left)
    lp, rp = [left.index(c) for c in range(n)], [right.index(c) for c in range(n)]
    output = []
    for value in values:
        r = (rp if encode else lp)[value]
        output.append((lp if encode else rp).index(r))
        lp = update_positions(lp, r, 1)
        rp = update_positions(rp, r + 1, 2)
    return output


def decode(raw):
    return {name: position_codec(raw[name]) for name in NAMES}


def regenerate(model, index, seed):
    reserved = model.text[len(model.text) * 8 // 10:]
    text = reserved[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(text) == 1036
    plain, at = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = [model.alphabet.index(c) for c in text[at:at + length]]
        at += length
    frequencies = Counter(x for row in plain.values() for x in row)
    groups = [2 * int(frequencies[i] > 0) for i in range(len(model.alphabet))]
    while sum(groups) < 83:
        chosen = max((i for i in range(len(groups)) if groups[i] < frequencies[i]),
                     key=lambda i: (frequencies[i] / (groups[i] + 1), -i))
        groups[chosen] += 1
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    pools, mapping, at = [], [0] * 83, 0
    for letter, count in enumerate(groups):
        pool = labels[at:at + count]
        pools.append(pool)
        for label in pool:
            mapping[label] = letter
        at += count
    for attempt in range(1, 101):
        raw, codes = {}, {}
        for name in NAMES:
            lp, rp, previous = list(range(83)), list(range(83)), None
            row, selected = [], []
            for letter in plain[name]:
                eligible = [x for x in pools[letter] if previous is None or rp[x] != lp[previous]]
                code = rng.choice(eligible)
                r = rp[code]
                previous = lp.index(r)
                row.append(previous)
                selected.append(code)
                lp, rp = update_positions(lp, r, 1), update_positions(rp, r + 1, 2)
            raw[name], codes[name] = row, selected
        if set(sum(raw.values(), [])) == set(range(83)):
            assert decode(raw) == codes
            assert all(position_codec(codes[name], encode=True) == raw[name] for name in NAMES)
            assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
            return {'status': 'PLANT_READY', 'raw': raw, 'codes': codes, 'plain': plain,
                    'mapping': mapping, 'carrier_attempts': attempt,
                    'observed_code_labels': len(set(sum(codes.values(), [])))}
    return {'status': 'UNKNOWN_CARRIER', 'carrier_attempts': 100}


def control_info(corpus, raw, permutation):
    assert sorted(permutation) == list(range(83))
    for name in NAMES:
        assert raw[name] == [permutation[x] for x in corpus[name]]
        assert Counter(raw[name]) == Counter(permutation[x] for x in corpus[name])
        assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
    before, after = decode(corpus), decode(raw)
    images = defaultdict(set)
    for name in NAMES:
        for a, b in zip(before[name], after[name]):
            images[a].add(b)
    inconsistent = sum(len(v) > 1 for v in images.values())
    equivalent = inconsistent == 0 and len({next(iter(v)) for v in images.values()}) == len(images)
    return {'changed_code_cells': sum(a != b for name in NAMES for a, b in zip(before[name], after[name])),
            'inconsistent_code_labels': inconsistent, 'global_code_renaming_equivalent': equivalent}


def main():
    path = ROOT / 'results/coupled_alphabets.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-coupled-alphabets-v1' and report['seed'] == SEED
    assert report['run_status'] == 'finished;independent audit pending'
    assert report['recipe'] == 'coupled83;numeric_initial_LR;align_r;Lremove1to41;Rextra1_remove2to41;sharedF;allfirstsymbols'
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['budget'] == {'restarts': 8, 'proposals_per_restart': 250000, 'seconds_per_fit': 600}
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    source = json.loads((HERE / 'resources/receipt.json').read_text())
    assert file_hash(HERE / 'resources/algorithm.pdf') == source['sha256']
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert report['lengths'] == dict(zip(NAMES, LENGTHS))
    target_codes = decode(corpus)
    assert digest(target_codes) == report['target_codes_sha256']
    controls = []
    assert len(report['control_metadata']) == 16 and report['control_gate_passed']
    for index, stored in enumerate(report['control_metadata']):
        permutation = random.Random(SEED + 400 + index).sample(range(83), 83)
        raw = {n: [permutation[x] for x in corpus[n]] for n in NAMES}
        info = control_info(corpus, raw, permutation)
        assert stored == dict(info, index=index, raw_sha256=digest(raw), permutation_sha256=digest(permutation), codes_sha256=digest(decode(raw)))
        assert info['changed_code_cells'] > 0 and not info['global_code_renaming_equivalent']
        controls.append(raw)
    resources = ROOT / 'experiments/homophonic_language/resources'
    receipt = json.loads((resources / 'receipt.json').read_text())
    for language, record in receipt['resources'].items():
        assert file_hash(resources / (language + '.txt')) == record['sha256']
    audit = {'schema': 'eyes-coupled-alphabets-independent-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)),
             'fit_checker_sha256': file_hash(ROOT / 'experiments/progressive_clock/check.py'),
             'scalar_checker_sha256': file_hash(ROOT / 'experiments/homophonic_language/check.py'),
             'modes': {}, 'scope': 'Fixed-initial-cipher-wheel coupled alphabet experiment,not a Noita solution.'}
    for mi, mode in enumerate(MODES):
        model, info = ScalarModel(mode), report['modes'][mode]
        assert model.alphabet == info['alphabet'] and model.normalized_sha256 == info['normalized_sha256']
        assert info['model_sha256'] == receipt['modes'][mode]['model_sha256']
        assert math.isclose(info['map_cost_bits'], 83 * math.log2(len(model.alphabet)), abs_tol=1e-8)
        seed = SEED + 10000 * mi
        sanity = check_sanity(info['sanity'], model, seed + 200)
        verified = {'sanity': sanity, 'recovery': [], 'admitted': info['admitted']}
        assert len(info['recovery']) == (2 if sanity else 0)
        for index, stored in enumerate(info['recovery']):
            planted = regenerate(model, index, seed + 100 + index)
            if planted['status'] == 'UNKNOWN_CARRIER':
                assert stored == dict(planted, passed=False)
                verified['recovery'].append(dict(stored))
                continue
            assert stored['status'] == 'PLANT_FITTED' and stored['seed'] == seed + 100 + index
            assert stored['reserved_offset'] == OFFSETS[index]
            assert stored['carrier_attempts'] == planted['carrier_attempts'] and stored['observed_code_labels'] == planted['observed_code_labels']
            for field, key in (('raw_sha256', 'raw'), ('codes_sha256', 'codes'), ('plaintext_sha256', 'plain')):
                assert stored[field] == digest(planted[key])
            assert stored['planted_mapping'] == planted['mapping'] and stored['planted_key_sha256'] == digest(planted['mapping'])
            fit = stored['fit']
            result = audit_fit(fit, planted['codes'], model, seed + 100 + index)
            accuracy = {'training': 0., 'suffix': 0.}
            if fit['status'] == 'HEURISTIC_CANDIDATE':
                for split in ('training', 'suffix'):
                    good = total = 0
                    for n in NAMES:
                        cut = len(planted['codes'][n]) * 2 // 3
                        positions = range(cut) if split == 'training' else range(cut, len(planted['codes'][n]))
                        for position in positions:
                            total += 1
                            good += fit['mapping'][planted['codes'][n][position]] == planted['plain'][n][position]
                    accuracy[split] = good / total
            assert accuracy == stored['accuracy']
            passed = fit['status'] == 'HEURISTIC_CANDIDATE' and min(accuracy.values()) >= .9
            passed = passed and result['training_constant_margin'] > 0 and result['suffix_constant_margin'] > 0
            assert passed == stored['passed']
            verified['recovery'].append(dict(result, accuracy=accuracy, passed=passed))
        admitted = sanity and len(verified['recovery']) == 2 and all(x['passed'] for x in verified['recovery'])
        assert admitted == info['admitted']
        if admitted:
            verified['real'] = audit_fit(info['real'], target_codes, model, seed + 300)
            assert len(info['controls']) == 16
            verified['controls'] = []
            for index, stored in enumerate(info['controls']):
                assert stored['index'] == index and stored['raw_sha256'] == digest(controls[index])
                derived = decode(controls[index])
                assert stored['codes_sha256'] == digest(derived)
                verified['controls'].append(audit_fit(stored, derived, model, seed + 500 + index))
            if info['real']['status'] == 'HEURISTIC_CANDIDATE' and all(x['status'] == 'HEURISTIC_CANDIDATE' for x in info['controls']):
                rank = sum(x['suffix_score']['total'] < info['real']['suffix_score']['total'] for x in info['controls'])
                assert rank == info['real_strictly_beats_controls']
                verified['real_strictly_beats_controls'] = rank
            else:
                assert 'real_strictly_beats_controls' not in info and info['comparison_status'].startswith('UNKNOWN_TIMEOUT')
        else:
            assert 'real' not in info and 'controls' not in info
        audit['modes'][mode] = verified
        print(mode, 'independent position-array/carrier/scalar/key/control audit;admitted=', admitted, flush=True)
    output = ROOT / 'results/coupled_alphabets_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('Audit SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
