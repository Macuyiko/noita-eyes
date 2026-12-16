"""N21: one frozen positional codec, unchanged N06 character-map recovery."""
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

NAMES = old.NAMES
MODES = old.MODES
SEED = 2026102720
OFFSETS = (24000, 25200)


def decode(raw):
    return {name: [(value - i) % 83 for i, value in enumerate(raw[name])] for name in NAMES}


def encode(codes):
    return {name: [(value + i) % 83 for i, value in enumerate(codes[name])] for name in NAMES}


def control(corpus, index):
    permutation = random.Random(SEED + 400 + index).sample(range(83), 83)
    return {name: [permutation[x] for x in corpus[name]] for name in NAMES}, permutation


def control_info(corpus, raw, permutation):
    for name in NAMES:
        assert len(raw[name]) == len(corpus[name])
        assert raw[name] == [permutation[x] for x in corpus[name]]
        assert Counter(raw[name]) == Counter(permutation[x] for x in corpus[name])
        assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
    original, changed = decode(corpus), decode(raw)
    images = defaultdict(set)
    for name in NAMES:
        for a, b in zip(original[name], changed[name]):
            images[a].add(b)
    inconsistent = sum(len(values) > 1 for values in images.values())
    equivalent = inconsistent == 0 and len({next(iter(values)) for values in images.values()}) == len(images)
    return {'changed_code_cells': sum(a != b for name in NAMES for a, b in zip(original[name], changed[name])),
            'inconsistent_code_labels': inconsistent, 'global_code_renaming_equivalent': equivalent}


def passage(model, lengths, index):
    reserved = model['values'][8 * len(model['values']) // 10:]
    selected = reserved[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(selected) == 1036, 'UNAVAILABLE_FROZEN_TEXT;no replacement'
    return old.chunks(selected, lengths)


def plant(model, lengths, index, seed):
    plain = passage(model, lengths, index)
    frequencies = Counter(value for name in NAMES for value in plain[name])
    groups = [int(frequencies[i] > 0) for i in range(model['size'])]
    for row in plain.values():
        for a, b in zip(row, row[1:]):
            if a == b:
                groups[a] = 2
    while sum(groups) < 83:
        choices = [i for i in range(model['size']) if groups[i] < frequencies[i]]
        assert choices
        chosen = max(choices, key=lambda i: (frequencies[i] / (groups[i] + 1), -i))
        groups[chosen] += 1
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    mapping, pools, at = [-1] * 83, [], 0
    for letter, count in enumerate(groups):
        pool = labels[at:at + count]
        pools.append(pool)
        for label in pool:
            mapping[label] = letter
        at += count
    singleton_failures = 0
    for attempt in range(1, 101):
        raw, codes, failed = {}, {}, False
        for name in NAMES:
            row, coded = [], []
            for i, letter in enumerate(plain[name]):
                choices = [value for value in pools[letter] if not row or (value + i) % 83 != row[-1]]
                if not choices:
                    failed = True
                    singleton_failures += 1
                    break
                value = rng.choice(choices)
                coded.append(value)
                row.append((value + i) % 83)
            if failed:
                break
            raw[name], codes[name] = row, coded
        if not failed and set(sum(raw.values(), [])) == set(range(83)) and set(sum(codes.values(), [])) == set(range(83)):
            assert decode(raw) == codes and encode(codes) == raw
            return {'status': 'PLANT_READY', 'raw': raw, 'codes': codes, 'plain': plain,
                    'mapping': mapping, 'carrier_attempts': attempt, 'singleton_failures': singleton_failures}
    return {'status': 'UNKNOWN_CARRIER', 'carrier_attempts': 100, 'singleton_failures': singleton_failures}


def main():
    corpus = old.load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    resources = ROOT / 'experiments/homophonic_language/resources'
    receipt = json.loads((resources / 'receipt.json').read_text())
    for name, record in receipt['resources'].items():
        assert old.file_hash(resources / (name + '.txt')) == record['sha256']
    models = {mode: old.build_model(mode) for mode in MODES}
    preflight = {}
    for mode, model in models.items():
        assert model['normalized_sha256'] == receipt['modes'][mode]['normalized_sha256']
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        for index in range(2):
            passage(model, lengths, index)
        preflight[mode] = {'reserved_chars': len(model['values']) - 8 * len(model['values']) // 10,
                           'offsets': list(OFFSETS), 'both_full_length': True}
    raw_controls, control_records = [], []
    for index in range(16):
        raw, permutation = control(corpus, index)
        info = control_info(corpus, raw, permutation)
        raw_controls.append(raw)
        control_records.append(dict(info, index=index, raw_sha256=old.digest(raw),
                                    permutation_sha256=old.digest(permutation), codes_sha256=old.digest(decode(raw))))
    nondegenerate = all(row['changed_code_cells'] > 0 and not row['global_code_renaming_equivalent'] for row in control_records)
    pinned = (ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'PROTOCOL.md',
              HERE / 'test_engine.py', ROOT / 'experiments/homophonic_language/run.py',
              ROOT / 'experiments/homophonic_language/language.py',
              ROOT / 'experiments/homophonic_language/test_scores.py',
              resources / 'receipt.json', resources / 'en.txt', resources / 'fi.txt',
              ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt')
    report = {'schema': 'eyes-progressive-clock-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'lengths': lengths,
              'recipe': 'F((ciphertext_i-i)mod83);panel_reset=0;step=+1;all_first_symbols_included',
              'budget': {'restarts': 8, 'proposals_per_restart': 250000, 'seconds_per_fit': 600},
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): old.file_hash(p) for p in pinned},
              'preflight': preflight, 'controls': control_records, 'control_gate_passed': nondegenerate,
              'target_codes_sha256': old.digest(decode(corpus)), 'modes': {}, 'run_status': 'running',
              'limitations': ['Classical hypothesis,not authenticated authoring mechanism or established language.',
                              'All target data previously exposed; retrospective splits and control comparisons,notpvalues.',
                              'One numeric clock only; no post-evaluation phase/step/header/skip variants.',
                              'Carrier constraint gives no doubles in plants; clock alone does not.',
                              'Full meaningful decode and independently distinguishing evidence still required.']}
    output = ROOT / 'results/progressive_clock.json'

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    if not nondegenerate:
        report['run_status'] = 'UNKNOWN_CONTROL;no fits'
        save()
        return
    for mode_index, mode in enumerate(MODES):
        model = models[mode]
        seed = SEED + 10000 * mode_index
        sanity = old.sanity(model, lengths, seed + 200)
        info = {'alphabet': model['alphabet'], 'normalized_sha256': model['normalized_sha256'],
                'model_sha256': model['model_sha256'], 'map_cost_bits': 83 * math.log2(model['size']),
                'sanity': sanity, 'recovery': [], 'admitted': False}
        report['modes'][mode] = info
        save()
        if not sanity['passed']:
            info['gate_failure'] = 'UNKNOWN_LANGUAGE_SANITY;no fits'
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
                'singleton_failures': planted['singleton_failures'], 'raw_sha256': old.digest(planted['raw']),
                'codes_sha256': old.digest(codes), 'plaintext_sha256': old.digest(planted['plain']),
                'planted_mapping': planted['mapping'], 'planted_key_sha256': old.digest(planted['mapping']),
                'fit': fitted, 'accuracy': accuracy, 'passed': passed})
            save()
            print(mode, 'plant', index, accuracy, 'passed=', passed, flush=True)
        if len(info['recovery']) != 2 or not all(item['passed'] for item in info['recovery']):
            info['gate_failure'] = 'recovery below frozen gate or unavailable carrier;no target/control fits'
            save()
            continue
        info['admitted'] = True
        codes = decode(corpus)
        info['real'] = old.evaluate(old.fit(codes, model, seed + 300), codes, model)
        info['control_fits'] = []
        save()
        for index, raw in enumerate(raw_controls):
            codes = decode(raw)
            fitted = old.evaluate(old.fit(codes, model, seed + 500 + index), codes, model)
            info['control_fits'].append(dict(fitted, index=index, raw_sha256=old.digest(raw), codes_sha256=old.digest(codes)))
            save()
        if info['real']['status'] == 'HEURISTIC_CANDIDATE' and all(row['status'] == 'HEURISTIC_CANDIDATE' for row in info['control_fits']):
            rank = sum(row['suffix_score']['total'] < info['real']['suffix_score']['total'] for row in info['control_fits'])
            info['real_strictly_beats_controls'] = rank
            print(mode, 'target beats', rank, '/16 controls', flush=True)
        else:
            info['comparison_status'] = 'UNKNOWN_TIMEOUT;no complete control comparison'
        save()
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', old.file_hash(output), flush=True)


if __name__ == '__main__':
    main()
