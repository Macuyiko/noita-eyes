"""Exact compact common-base search, with independently encoded recovery plants."""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import numba
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'experiments/homophonic_language'))
from eyes import NAMES, load_corpus, validate
from language import MODES, build_model, digest, file_hash, monogram_table
from experiments.homophonic_language.run import fit, evaluate, accuracies, chunks, layout, anneal

SEED = 2026102708
CAP = 42


def flatten(corpus, training=False):
    segments = [np.array(corpus[name][:2 * len(corpus[name]) // 3] if training else corpus[name], dtype=np.int64)
                for name in NAMES]
    lengths = np.array(list(map(len, segments)), dtype=np.int64)
    starts = np.concatenate((np.zeros(1, dtype=np.int64), np.cumsum(lengths)[:-1]))
    return np.concatenate(segments), starts, lengths


@njit
def search(raw, starts, lengths, prime, cap, inverses):
    limit = prime * (prime - 1)
    failures = np.empty((limit, 5), dtype=np.int64)
    survivors = np.empty((limit, 3), dtype=np.int64)
    rejected, passed = 0, 0
    for a in range(1, prime):
        for b in range(prime):
            seen = np.zeros(prime, dtype=np.bool_)
            support = 0
            failed = False
            for panel in range(len(starts)):
                positions = np.arange(prime, dtype=np.int64)
                for offset in range(lengths[panel]):
                    top = -1
                    for card in range(prime):
                        new = inverses[a] * (positions[card] - b) % prime
                        positions[card] = new
                        if new == 0:
                            top = card
                    observed = raw[starts[panel] + offset]
                    head = positions[observed]
                    if not seen[head]:
                        seen[head] = True
                        support += 1
                    if support > cap:
                        failures[rejected, 0] = a
                        failures[rejected, 1] = b
                        failures[rejected, 2] = panel
                        failures[rejected, 3] = offset
                        failures[rejected, 4] = support
                        rejected += 1
                        failed = True
                        break
                    positions[top] = head
                    positions[observed] = 0
                if failed:
                    break
            if not failed:
                survivors[passed, 0] = a
                survivors[passed, 1] = b
                survivors[passed, 2] = support
                passed += 1
    return failures[:rejected], survivors[:passed]


@njit
def decode_core(raw, starts, lengths, a, b, prime, inverse_a):
    output = np.empty(len(raw), dtype=np.int64)
    for panel in range(len(starts)):
        positions = np.arange(prime, dtype=np.int64)
        for offset in range(lengths[panel]):
            top = -1
            for card in range(prime):
                new = inverse_a * (positions[card] - b) % prime
                positions[card] = new
                if new == 0:
                    top = card
            observed = raw[starts[panel] + offset]
            head = positions[observed]
            output[starts[panel] + offset] = head
            positions[top] = head
            positions[observed] = 0
    return output


def decode(corpus, base, prime=83):
    raw, starts, lengths = flatten(corpus)
    output = decode_core(raw, starts, lengths, base['a'], base['b'], prime, pow(base['a'], -1, prime))
    return {name: output[start:start + length].tolist() for name, start, length in zip(NAMES, starts, lengths)}


def scan(corpus, prime=83, cap=CAP):
    arrays = flatten(corpus, training=True)
    inverses = np.array([0] + [pow(a, -1, prime) for a in range(1, prime)], dtype=np.int64)
    failures, survivors = search(*arrays, prime, cap, inverses)
    assert len(failures) + len(survivors) == prime * (prime - 1)
    transcript = failures.tolist()
    cells = Counter((NAMES[row[2]], row[3]) for row in transcript)
    result = {'status': 'TRAINING_SURVIVOR' if len(survivors) else 'EXCLUDED_IN_STATED_SCOPE',
              'keys_examined': prime * (prime - 1), 'cap': cap,
              'training_cells': int(np.sum(arrays[2])), 'training_survivors': survivors.tolist(),
              'rejected_keys': len(failures), 'ordered_rejection_transcript_sha256': digest(transcript),
              'first_failure_coordinate_counts': [{'panel': name, 'position': position, 'keys': count}
                  for (name, position), count in sorted(cells.items())]}
    if len(survivors):
        a, b, support = min(survivors.tolist(), key=lambda x: (x[2], x[0], x[1]))
        result['selected_base'] = {'a': a, 'b': b, 'training_selector_count': support}
        result['selected_base_sha256'] = digest(result['selected_base'])
    return result


def base_evaluation(result, corpus, prime=83):
    if result['status'] != 'TRAINING_SURVIVOR':
        return result
    coded = decode(corpus, result['selected_base'], prime)
    training = {h for name in NAMES for h in coded[name][:2 * len(coded[name]) // 3]}
    suffix = {h for name in NAMES for h in coded[name][2 * len(coded[name]) // 3:]}
    result = dict(result, full_selector_sha256=digest(coded), training_selectors=sorted(training),
                  suffix_selectors=sorted(suffix), new_suffix_selectors=sorted(suffix - training),
                  full_selector_count=len(training | suffix), full_cap_pass=len(training | suffix) <= result['cap'])
    return result


def encode(heads, a, b, prime=83, deck=None):
    state = list(range(prime)) if deck is None else list(deck)
    permutation = [(a * i + b) % prime for i in range(prime)]
    output = []
    for head in heads:
        state = [state[index] for index in permutation]
        state[0], state[head] = state[head], state[0]
        output.append(state[0])
    return output, state


def forecast(prefix, selector_suffix, base):
    permutation = [(base['a'] * i + base['b']) % 83 for i in range(83)]
    state = list(range(83))
    for observed in prefix:
        state = [state[index] for index in permutation]
        head = state.index(observed)
        state[0], state[head] = state[head], state[0]
    return encode(selector_suffix, base['a'], base['b'], deck=state)[0]


def direct_scan(corpus, prime, cap):
    failures, survivors = [], []
    for a in range(1, prime):
        for b in range(prime):
            support = set()
            failed = False
            for panel, name in enumerate(NAMES):
                state = list(range(prime))
                for position, observed in enumerate(corpus[name][:2 * len(corpus[name]) // 3]):
                    state = [state[(a * i + b) % prime] for i in range(prime)]
                    head = state.index(observed)
                    support.add(head)
                    if len(support) > cap:
                        failures.append([a, b, panel, position, len(support)])
                        failed = True
                        break
                    state[0], state[head] = state[head], state[0]
                if failed:
                    break
            if not failed:
                survivors.append([a, b, len(support)])
    return failures, survivors


def tiny_gate():
    rng = random.Random(SEED + 1)
    counts = Counter()
    for index in range(32):
        if index % 2:
            a, b = rng.randrange(1, 5), rng.randrange(5)
            heads = rng.sample(range(5), 2)
            corpus = {name: encode([rng.choice(heads) for _ in range(24)], a, b, 5)[0] for name in NAMES}
        else:
            corpus = {name: [rng.randrange(5) for _ in range(24)] for name in NAMES}
        exact = scan(corpus, 5, 2)
        failures, survivors = direct_scan(corpus, 5, 2)
        assert exact['training_survivors'] == survivors
        assert exact['ordered_rejection_transcript_sha256'] == digest(failures)
        counts[exact['status']] += 1
    return dict(counts)


def plant(model, lengths, index, seed):
    reserved = model['values'][8 * len(model['values']) // 10:]
    plain = chunks(reserved[20000 + 3500 * index:20000 + 3500 * index + 1036], lengths)
    characters = sorted({x for row in plain.values() for x in row})
    rng = random.Random(seed)
    for attempt in range(100):
        a, b = rng.randrange(1, 83), rng.randrange(83)
        permutation = [(a * i + b) % 83 for i in range(83)]
        unused, cycles = set(range(83)), []
        while unused:
            cycle, position = [], min(unused)
            while position not in cycle:
                cycle.append(position)
                position = permutation[position]
            unused -= set(cycle)
            cycles.append(cycle)
        other_cycles = [cycle for cycle in cycles if 0 not in cycle]
        if len(other_cycles) > len(characters):
            continue
        forbidden = pow(a, -1, 83) * (-b) % 83
        heads = [rng.choice(cycle) for cycle in other_cycles]
        available = [h for h in range(83) if h != forbidden and h not in heads]
        heads += rng.sample(available, len(characters) - len(heads))
        rng.shuffle(heads)
        char_to_head = dict(zip(characters, heads))
        coded = {name: [char_to_head[c] for c in plain[name]] for name in NAMES}
        raw = {name: encode(coded[name], a, b)[0] for name in NAMES}
        if len({x for row in raw.values() for x in row}) != 83:
            continue
        validate(raw)
        assert not any(x == y for row in raw.values() for x, y in zip(row, row[1:]))
        assert decode(raw, {'a': a, 'b': b}) == coded
        key = {'a': a, 'b': b, 'character_to_head': [[c, char_to_head[c]] for c in characters]}
        return raw, coded, plain, key, attempt + 1
    raise RuntimeError('plant key/full-alphabet conditioning limit')


def main():
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    dependency = ROOT / 'experiments/homophonic_language'
    receipt_path = dependency / 'resources/receipt.json'
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    output = ROOT / 'results/affine_top_swap.json'
    report = {'schema': 'eyes-affine-base-top-swap-v1', 'seed': SEED,
        'coordinates': 'zero-based, header-inclusive, half-open', 'total_symbols_loaded': 1036,
        'lengths': lengths, 'cap': CAP, 'keys_per_scan': 6806, 'base_key_cost_bits': math.log2(6806),
        'versions': {'numpy': np.__version__, 'numba': numba.__version__},
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'PROTOCOL.md',
            dependency / 'run.py', dependency / 'language.py', receipt_path,
            dependency / 'resources/en.txt', dependency / 'resources/fi.txt')},
        'limitations': ['Affine common base, identity reset, one top swap and <=42 selectors are hypotheses.',
            'All target cells already inspected; real evaluation is retrospective.',
            'Known-input synthetic forecasts do not imply Noita plaintext is known.',
            'No arbitrary initial key, non-affine base, multiple swaps or historical authorship is identified.'],
        'tiny_gate': tiny_gate(), 'mechanical_gate_passed': False, 'plants': {}, 'run_status': 'calibrating'}

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    mechanical_pass = True
    models = {mode: build_model(mode) for mode in MODES}
    warm = layout([np.arange(8, dtype=np.int64)])
    warm_model = models[MODES[0]]
    anneal(*warm, warm_model['quad_scores'], monogram_table(8, warm_model['unigrams']),
           warm_model['unigrams'], 16, SEED)
    print('Tiny exact arithmetic gate:', report['tiny_gate'], flush=True)
    language_pass = {}
    for mode_index, mode in enumerate(MODES):
        seed, model = SEED + 10_000 * mode_index, models[mode]
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        report['plants'][mode] = []
        language_pass[mode] = True
        for index in range(2):
            raw, coded, plain, key, attempts = plant(model, lengths, index, seed + 100 + index)
            scanned = scan(raw)
            selected = scanned.get('selected_base', {})
            correct_base = selected.get('a') == key['a'] and selected.get('b') == key['b']
            predictions, right, total = {}, 0, 0
            if scanned['status'] == 'TRAINING_SURVIVOR':
                for name in NAMES:
                    at = 2 * len(raw[name]) // 3
                    predictions[name] = forecast(raw[name][:at], coded[name][at:], selected)
                    right += sum(a == b for a, b in zip(predictions[name], raw[name][at:]))
                    total += len(predictions[name])
            good = correct_base and right == total == 348
            mechanical_pass &= good
            item = {'seed': seed + 100 + index, 'key_draws': attempts, 'true_key': key,
                'true_key_sha256': digest(key), 'raw_sha256': digest(raw), 'coded_sha256': digest(coded),
                'plaintext_sha256': digest(plain), 'scan': scanned, 'mechanical_passed': good,
                'frozen_known_input_forecast': {'correct': right, 'cells': total, 'sha256': digest(predictions)}}
            if good:
                derived = decode(raw, selected)
                fitted = evaluate(fit(derived, model, seed + 100 + index), derived, model)
                accuracy = accuracies(fitted, derived, plain)
                admitted = (min(accuracy.values()) >= 0.90 and fitted['status'] == 'HEURISTIC_CANDIDATE'
                    and fitted['training_score']['total'] > fitted['constant_baselines']['training_best']
                    and fitted['suffix_score']['total'] > fitted['constant_baselines']['suffix_best'])
                item.update(language_fit=fitted, language_accuracy=accuracy, language_passed=admitted)
                language_pass[mode] &= admitted
            else:
                language_pass[mode] = False
            report['plants'][mode].append(item)
            save()
            print(mode, index, 'base_recovered=', correct_base, 'forecast=', right, '/', total, flush=True)
    report.update(mechanical_gate_passed=mechanical_pass, language_gates=language_pass)
    if mechanical_pass:
        datasets = [('real', corpus)]
        for index in range(8):
            permutation = random.Random(SEED + 400 + index).sample(range(83), 83)
            datasets.append(('control_' + str(index), {name: [permutation[x] for x in corpus[name]] for name in NAMES}))
        report['datasets'] = {}
        for label, data in datasets:
            result = base_evaluation(scan(data), data)
            item = {'raw_sha256': digest(data), 'scan': result, 'language_fits': {}}
            if result['status'] == 'TRAINING_SURVIVOR':
                coded = decode(data, result['selected_base'])
                for mode_index, mode in enumerate(MODES):
                    if language_pass[mode]:
                        fit_seed = SEED + 10_000 * mode_index + (300 if label == 'real' else 500 + int(label[8:]))
                        item['language_fits'][mode] = evaluate(fit(coded, models[mode], fit_seed), coded, models[mode])
            report['datasets'][label] = item
            save()
            print(label, result['status'], 'survivors=', len(result['training_survivors']), flush=True)
    report['run_status'] = 'finished; independent audit pending'
    save()
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
