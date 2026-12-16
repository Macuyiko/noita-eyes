"""Frozen sum-code ciphertext feedback; unchanged N06 map optimizer."""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'experiments/homophonic_language'))
from experiments.homophonic_language import run as old

NAMES, MODES = old.NAMES, old.MODES
SEED, OFFSETS = 2026102724, (1500, 4500)


def decode(raw):
    output = {}
    for name in NAMES:
        previous, row = 0, []
        for value in raw[name]:
            row.append((value + previous) % 83)
            previous = value
        output[name] = row
    return output


def encode(codes):
    output = {}
    for name in NAMES:
        previous, row = 0, []
        for code in codes[name]:
            previous = (code - previous) % 83
            row.append(previous)
        output[name] = row
    return output


def passage(model, lengths, index):
    values = model['values'][8 * len(model['values']) // 10:]
    selected = values[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(selected) == 1036, 'UNAVAILABLE_FROZEN_TEXT;no replacement'
    return old.chunks(selected, lengths)


def plant(model, lengths, index, seed):
    plain = passage(model, lengths, index)
    frequencies = Counter(x for row in plain.values() for x in row)
    groups = [2 * int(frequencies[i] > 0) for i in range(model['size'])]
    assert sum(groups) <= 83
    while sum(groups) < 83:
        choices = [i for i in range(model['size']) if groups[i] < frequencies[i]]
        chosen = max(choices, key=lambda i: (frequencies[i] / (groups[i] + 1), -i))
        groups[chosen] += 1
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    mapping, pools, at = [0] * 83, [], 0
    for letter, count in enumerate(groups):
        pool = labels[at:at + count]
        pools.append(pool)
        for code in pool:
            mapping[code] = letter
        at += count
    for attempt in range(1, 101):
        raw, codes = {}, {}
        for name in NAMES:
            previous, row, selected = 0, [], []
            for letter in plain[name]:
                choices = [x for x in pools[letter] if not row or x != 2 * previous % 83]
                assert choices
                code = rng.choice(choices)
                previous = (code - previous) % 83
                row.append(previous)
                selected.append(code)
            raw[name], codes[name] = row, selected
        if set(sum(raw.values(), [])) == set(range(83)):
            assert decode(raw) == codes and encode(codes) == raw
            assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
            return {'status': 'PLANT_READY', 'raw': raw, 'codes': codes, 'plain': plain,
                    'mapping': mapping, 'carrier_attempts': attempt,
                    'observed_code_labels': len(set(sum(codes.values(), [])))}
    return {'status': 'UNKNOWN_CARRIER', 'carrier_attempts': 100}


def control(corpus, index):
    permutation = [0] + random.Random(SEED + 400 + index).sample(range(1, 83), 82)
    return {name: [permutation[x] for x in corpus[name]] for name in NAMES}, permutation


def control_info(corpus, raw, permutation):
    assert sorted(permutation) == list(range(83)) and permutation[0] == 0
    for name in NAMES:
        assert len(raw[name]) == len(corpus[name])
        assert raw[name] == [permutation[x] for x in corpus[name]]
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
    corpus = old.load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    resources = ROOT / 'experiments/homophonic_language/resources'
    receipt = json.loads((resources / 'receipt.json').read_text())
    for language, record in receipt['resources'].items():
        assert old.file_hash(resources / (language + '.txt')) == record['sha256']
    source = json.loads((HERE / 'resources/receipt.json').read_text())
    assert old.file_hash(HERE / 'resources/vigenere-tableau.pdf') == source['sha256']
    models = {mode: old.build_model(mode) for mode in MODES}
    for mode, model in models.items():
        assert model['normalized_sha256'] == receipt['modes'][mode]['normalized_sha256']
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        for index in range(2):
            passage(model, lengths, index)
    controls, metadata = [], []
    for index in range(16):
        raw, permutation = control(corpus, index)
        info = control_info(corpus, raw, permutation)
        controls.append(raw)
        metadata.append(dict(info, index=index, raw_sha256=old.digest(raw),
                             permutation_sha256=old.digest(permutation), codes_sha256=old.digest(decode(raw))))
    nondegenerate = all(x['changed_code_cells'] > 0 and not x['global_code_renaming_equivalent'] for x in metadata)
    pinned = (ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'PROTOCOL.md', HERE / 'test_engine.py',
              HERE / 'prepare.py', HERE / 'resources/receipt.json', HERE / 'resources/vigenere-tableau.pdf',
              ROOT / 'experiments/homophonic_language/run.py', ROOT / 'experiments/homophonic_language/language.py',
              ROOT / 'experiments/homophonic_language/test_scores.py', resources / 'en.txt', resources / 'fi.txt',
              resources / 'receipt.json')
    report = {'schema': 'eyes-variant-beaufort-feedback-v1', 'seed': SEED,
              'recipe': 'F((current+previous)mod83);previousraw0reset;allfirstsymbols',
              'coordinates': 'zero-based,header-inclusive,half-open', 'lengths': lengths,
              'budget': {'restarts': 8, 'proposals_per_restart': 250000, 'seconds_per_fit': 600},
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): old.file_hash(p) for p in pinned},
              'target_codes_sha256': old.digest(decode(corpus)), 'control_metadata': metadata,
              'control_gate_passed': nondegenerate, 'modes': {}, 'run_status': 'running',
              'limitations': ['Classical source,not authenticated Noita construction.',
                              'Numeric alphabet/reset/homophony are hypotheses,no cribs or header exceptions.',
                              'Minimum2carriers yields no doubles in plants;clock alone does not.',
                              'Unused carrier entries can remain unlearned;accuracy is not fullkey recovery.',
                              'Exposed target,retrospective sensitivities,notpvalues;complete meaning still required.']}
    output = ROOT / 'results/variant_feedback.json'

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    if not nondegenerate:
        report['run_status'] = 'UNKNOWN_CONTROL;no fits'
        save()
        return
    for mi, mode in enumerate(MODES):
        model, seed = models[mode], SEED + 10000 * mi
        sanity = old.sanity(model, lengths, seed + 200)
        info = {'alphabet': model['alphabet'], 'normalized_sha256': model['normalized_sha256'],
                'model_sha256': model['model_sha256'], 'map_cost_bits': 83 * math.log2(model['size']),
                'sanity': sanity, 'recovery': [], 'admitted': False}
        report['modes'][mode] = info
        save()
        if not sanity['passed']:
            info['gate_failure'] = 'UNKNOWN_LANGUAGE_SANITY'
            save()
            continue
        for index in range(2):
            planted = plant(model, lengths, index, seed + 100 + index)
            if planted['status'] != 'PLANT_READY':
                info['recovery'].append(dict(planted, passed=False))
                save()
                continue
            codes = planted['codes']
            fitted = old.evaluate(old.fit(codes, model, seed + 100 + index), codes, model)
            accuracy = old.accuracies(fitted, codes, planted['plain'])
            passed = (fitted['status'] == 'HEURISTIC_CANDIDATE' and min(accuracy.values()) >= .9 and
                      fitted['training_score']['total'] > fitted['constant_baselines']['training_best'] and
                      fitted['suffix_score']['total'] > fitted['constant_baselines']['suffix_best'])
            info['recovery'].append({'status': 'PLANT_FITTED', 'seed': seed + 100 + index,
                'reserved_offset': OFFSETS[index], 'carrier_attempts': planted['carrier_attempts'],
                'observed_code_labels': planted['observed_code_labels'], 'raw_sha256': old.digest(planted['raw']),
                'codes_sha256': old.digest(codes), 'plaintext_sha256': old.digest(planted['plain']),
                'planted_mapping': planted['mapping'], 'planted_key_sha256': old.digest(planted['mapping']),
                'fit': fitted, 'accuracy': accuracy, 'passed': passed})
            save()
            print(mode, 'plant', index, accuracy, 'passed=', passed, flush=True)
        if len(info['recovery']) != 2 or not all(x['passed'] for x in info['recovery']):
            info['gate_failure'] = 'capability incomplete/failed;no target/control fits'
            save()
            continue
        info['admitted'] = True
        codes = decode(corpus)
        info['real'] = old.evaluate(old.fit(codes, model, seed + 300), codes, model)
        info['controls'] = []
        save()
        for index, raw in enumerate(controls):
            codes = decode(raw)
            fitted = old.evaluate(old.fit(codes, model, seed + 500 + index), codes, model)
            info['controls'].append(dict(fitted, index=index, raw_sha256=old.digest(raw), codes_sha256=old.digest(codes)))
            save()
        if info['real']['status'] == 'HEURISTIC_CANDIDATE' and all(x['status'] == 'HEURISTIC_CANDIDATE' for x in info['controls']):
            rank = sum(x['suffix_score']['total'] < info['real']['suffix_score']['total'] for x in info['controls'])
            info['real_strictly_beats_controls'] = rank
            print(mode, 'target beats', rank, '/16controls', flush=True)
        else:
            info['comparison_status'] = 'UNKNOWN_TIMEOUT;no complete rank'
        save()
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', old.file_hash(output), flush=True)


if __name__ == '__main__':
    main()
