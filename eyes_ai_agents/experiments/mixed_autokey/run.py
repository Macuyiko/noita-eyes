"""Stage1 only: frozen mixed-autokey synthetic recovery, never target fitting."""
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'experiments/homophonic_language'))
from experiments.homophonic_language import run as old
from experiments.mixed_autokey import engine

NAMES, MODES = old.NAMES, old.MODES
SEED = 2026102722
OFFSETS = (9000, 11000)
ROUNDS, BLOCK, LIMIT = 2000, 1000, 600


def codes_for(raw, q):
    result = {}
    for name in NAMES:
        previous, row = 0, []
        for value in raw[name]:
            row.append((q[value] - q[previous]) % 83)
            previous = value
        result[name] = row
    return result


def passage(model, lengths, index):
    values = model['values']
    band = values[7 * len(values) // 10:8 * len(values) // 10]
    selected = band[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(selected) == 1036, 'UNAVAILABLE_FROZEN_TEXT;no replacement'
    return old.chunks(selected, lengths)


def plant(model, lengths, index, seed):
    plain = passage(model, lengths, index)
    frequencies = Counter(x for row in plain.values() for x in row)
    groups = [int(frequencies[i] > 0) for i in range(model['size'])]
    while sum(groups) < 82:
        choices = [i for i in range(model['size']) if groups[i] < frequencies[i]]
        selected = max(choices, key=lambda i: (frequencies[i] / (groups[i] + 1), -i))
        groups[selected] += 1
    rng = random.Random(seed)
    q = [0, 1] + rng.sample(range(2, 83), 81)
    inverse = [q.index(i) for i in range(83)]
    labels = list(range(1, 83))
    rng.shuffle(labels)
    mapping, pools, at = [0] * 83, [], 0
    for letter, count in enumerate(groups):
        pool = labels[at:at + count]
        pools.append(pool)
        for label in pool:
            mapping[label] = letter
        at += count
    for attempt in range(1, 101):
        raw, codes = {}, {}
        for name in NAMES:
            coordinate, row, selected = 0, [], []
            for letter in plain[name]:
                code = rng.choice(pools[letter])
                coordinate = (coordinate + code) % 83
                row.append(inverse[coordinate])
                selected.append(code)
            raw[name], codes[name] = row, selected
        if set(sum(raw.values(), [])) == set(range(83)) and set(sum(codes.values(), [])) == set(range(1, 83)):
            assert codes_for(raw, q) == codes
            assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
            return {'status': 'PLANT_READY', 'raw': raw, 'codes': codes, 'plain': plain,
                    'q': q, 'mapping': mapping, 'carrier_attempts': attempt}
    return {'status': 'UNKNOWN_CARRIER', 'carrier_attempts': 100}


def prefix_score(raw, q, mapping, model):
    prefixes = {name: raw[name][:2 * len(raw[name]) // 3] for name in NAMES}
    codes = codes_for(prefixes, q)
    return old.score_segments([np.array([mapping[x] for x in codes[name]]) for name in NAMES], model)


def fit(raw, model, seed):
    prefixes = [raw[name][:2 * len(raw[name]) // 3] for name in NAMES]
    layout = engine.make_layout(prefixes)
    mono = old.monogram_table(sum(map(len, prefixes)), model['unigrams'])
    state = engine.initialize(layout, model['unigrams'], model['quad_scores'], mono, seed)
    scratch = engine.scratch_for(layout, model['size'])
    started, completed = time.monotonic(), 0
    for round_index in range(ROUNDS):
        if time.monotonic() - started >= LIMIT:
            break
        engine.advance(layout, state, scratch, engine.TEMPERATURES, model['quad_scores'], mono, BLOCK, round_index)
        completed += 1
    candidates = []
    for index in range(8):
        q, mapping = state.best_q[index].tolist(), state.best_key[index].tolist()
        score = prefix_score(raw, q, mapping, model)
        assert math.isclose(score['total'], state.best_scores[index], abs_tol=1e-5)
        candidates.append({'temperature_index': index, 'temperature': float(engine.TEMPERATURES[index]),
            'q': q, 'mapping': mapping, 'q_sha256': old.digest(q), 'mapping_sha256': old.digest(mapping),
            'key_sha256': old.digest({'q': q, 'mapping': mapping}), 'training_score': score,
            'F_proposals': int(state.stats[index, 0]), 'F_accepted': int(state.stats[index, 1]),
            'q_proposals': int(state.stats[index, 2]), 'q_accepted': int(state.stats[index, 3])})
    selected = max(range(8), key=lambda i: candidates[i]['training_score']['total'])
    key = candidates[selected]
    return {'status': 'HEURISTIC_CANDIDATE' if completed == ROUNDS else 'UNKNOWN_TIMEOUT',
            'seed': seed, 'completed_rounds': completed, 'proposals': 8 * completed * BLOCK,
            'seconds': round(time.monotonic() - started, 6), 'temperature_candidates': candidates,
            'exchange_attempts': state.exchange_attempts.tolist(), 'exchange_accepts': state.exchange_accepts.tolist(),
            'selection': 'highest recomputed training score among8temperature-best keys;ties first',
            'selected_temperature_index': selected, 'q': key['q'], 'mapping': key['mapping'],
            'key_sha256': key['key_sha256'], 'training_score': key['training_score']}


def evaluate(fitted, raw, model):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        return fitted
    return old.evaluate(fitted, codes_for(raw, fitted['q']), model)


def warmup(model):
    layout = engine.make_layout([list(range(8)) for _ in NAMES])
    mono = old.monogram_table(len(layout.current), model['unigrams'])
    state = engine.initialize(layout, model['unigrams'], model['quad_scores'], mono, 1)
    engine.advance(layout, state, engine.scratch_for(layout, model['size']), engine.TEMPERATURES,
                   model['quad_scores'], mono, 1, 0)


def main():
    # This stage loads/validates the full target only for its lengths and hash.
    # No target objective, q, character map, controls or candidate is fitted.
    corpus = old.load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    resources = ROOT / 'experiments/homophonic_language/resources'
    receipt = json.loads((resources / 'receipt.json').read_text())
    for language, record in receipt['resources'].items():
        assert old.file_hash(resources / (language + '.txt')) == record['sha256']
    models = {mode: old.build_model(mode) for mode in MODES}
    for mode, model in models.items():
        assert model['normalized_sha256'] == receipt['modes'][mode]['normalized_sha256']
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        for index in range(2):
            passage(model, lengths, index)
    warmup(models[MODES[0]])
    pinned = (ROOT / 'data/corpus.json', Path(__file__), HERE / 'engine.py', HERE / 'PROTOCOL.md',
              HERE / 'test_engine.py', ROOT / 'experiments/homophonic_language/run.py',
              ROOT / 'experiments/homophonic_language/language.py', resources / 'en.txt', resources / 'fi.txt',
              resources / 'receipt.json', ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt')
    report = {'schema': 'eyes-mixed-autokey-gates-v1', 'seed': SEED, 'stage': 'synthetic-only',
              'coordinates': 'zero-based,header-inclusive,half-open', 'lengths': lengths,
              'budget': {'rounds': ROUNDS, 'proposals_per_round_per_replica': BLOCK, 'replicas': 8,
                         'temperatures': engine.TEMPERATURES.tolist(), 'seconds_per_fit': LIMIT},
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): old.file_hash(p) for p in pinned},
              'target_fits': 0, 'control_fits': 0, 'modes': {}, 'run_status': 'running',
              'limitations': ['Stage1 capability only; no Noita candidate fitting.',
                              'Failed/timeout recovery meansUNKNOWN,not a cipher/language exclusion.',
                              'Replicas/modes/passages are not independent source replications.',
                              'No target fits before independent admission; no post-evaluation tuning.']}
    output = ROOT / 'results/mixed_autokey_gates.json'

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    for mode_index, mode in enumerate(MODES):
        model, seed = models[mode], SEED + 10000 * mode_index
        sanity = old.sanity(model, lengths, seed + 50)
        info = {'alphabet': model['alphabet'], 'normalized_sha256': model['normalized_sha256'],
                'model_sha256': model['model_sha256'], 'band_chars': 8 * len(model['values']) // 10 - 7 * len(model['values']) // 10,
                'map_and_gauge_key_cost_bits': math.lgamma(82) / math.log(2) + 83 * math.log2(model['size']),
                'sanity': sanity, 'recovery': [], 'gates_passed': False}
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
            fitted = evaluate(fit(planted['raw'], model, seed + 200 + index), planted['raw'], model)
            decoded_codes = codes_for(planted['raw'], fitted['q'])
            accuracy = old.accuracies(fitted, decoded_codes, planted['plain'])
            passed = (fitted['status'] == 'HEURISTIC_CANDIDATE' and min(accuracy.values()) >= .9 and
                      fitted['training_score']['total'] > fitted['constant_baselines']['training_best'] and
                      fitted['suffix_score']['total'] > fitted['constant_baselines']['suffix_best'])
            oracle = evaluate({'status': 'HEURISTIC_CANDIDATE', 'q': planted['q'], 'mapping': planted['mapping'],
                               'training_score': prefix_score(planted['raw'], planted['q'], planted['mapping'], model)},
                              planted['raw'], model)
            info['recovery'].append({'status': 'PLANT_FITTED', 'plant_seed': seed + 100 + index,
                'fit_seed': seed + 200 + index, 'band_offset': OFFSETS[index], 'carrier_attempts': planted['carrier_attempts'],
                'raw_sha256': old.digest(planted['raw']), 'codes_sha256': old.digest(planted['codes']),
                'plaintext_sha256': old.digest(planted['plain']), 'planted_q': planted['q'],
                'planted_mapping': planted['mapping'], 'planted_key_sha256': old.digest({'q': planted['q'], 'mapping': planted['mapping']}),
                'fit': fitted, 'accuracy': accuracy, 'passed': passed,
                'oracle_no_refit': {'training_score': oracle['training_score'], 'suffix_score': oracle['suffix_score']}})
            save()
            print(mode, 'plant', index, accuracy, 'passed=', passed, 'rounds=', fitted['completed_rounds'], flush=True)
        info['gates_passed'] = len(info['recovery']) == 2 and all(row['passed'] for row in info['recovery'])
        save()
    report['run_status'] = 'finished;independent gate audit required before target fitting'
    save()
    print('Report SHA256:', old.file_hash(output), flush=True)


if __name__ == '__main__':
    main()
