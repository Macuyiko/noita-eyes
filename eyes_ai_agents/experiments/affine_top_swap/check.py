"""Independent actual-deck enumeration and frozen known-input forecasts."""
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.check import (
    ScalarModel, MODES, NAMES, LENGTHS, digest, file_hash, verify_fit,
)

SEED = 2026102708


def encode(selectors, a, b, prime=83, initial=None):
    state = list(range(prime)) if initial is None else list(initial)
    permutation = [(a * i + b) % prime for i in range(prime)]
    output = []
    for head in selectors:
        state = [state[index] for index in permutation]
        state[0], state[head] = state[head], state[0]
        output.append(state[0])
    return output, state


def decode(corpus, base, prime=83):
    permutation = [(base['a'] * i + base['b']) % prime for i in range(prime)]
    result = {}
    for name in NAMES:
        state, row = list(range(prime)), []
        for observed in corpus[name]:
            state = [state[index] for index in permutation]
            head = state.index(observed)
            row.append(head)
            state[0], state[head] = state[head], state[0]
        assert encode(row, base['a'], base['b'], prime)[0] == corpus[name]
        result[name] = row
    return result


def exhaustive(corpus, prime=83, cap=42):
    failures, survivors = [], []
    for a in range(1, prime):
        for b in range(prime):
            permutation = [(a * i + b) % prime for i in range(prime)]
            support = set()
            failed = False
            for panel, name in enumerate(NAMES):
                state = list(range(prime))
                for position, observed in enumerate(corpus[name][:2 * len(corpus[name]) // 3]):
                    state = [state[index] for index in permutation]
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


def verify_scan(corpus, fitted, prime=83, cap=42):
    failures, survivors = exhaustive(corpus, prime, cap)
    assert len(failures) + len(survivors) == prime * (prime - 1) == fitted['keys_examined']
    assert digest(failures) == fitted['ordered_rejection_transcript_sha256']
    assert survivors == fitted['training_survivors'] and len(failures) == fitted['rejected_keys']
    cells = Counter((NAMES[row[2]], row[3]) for row in failures)
    assert fitted['first_failure_coordinate_counts'] == [
        {'panel': name, 'position': position, 'keys': count} for (name, position), count in sorted(cells.items())]
    if survivors:
        a, b, support = min(survivors, key=lambda x: (x[2], x[0], x[1]))
        assert fitted['selected_base'] == {'a': a, 'b': b, 'training_selector_count': support}
        assert digest(fitted['selected_base']) == fitted['selected_base_sha256']
    else:
        assert fitted['status'] == 'EXCLUDED_IN_STATED_SCOPE'
    return len(survivors)


def regenerate(model, index, seed):
    reserved = model.text[8 * len(model.text) // 10:]
    text = reserved[20000 + 3500 * index:20000 + 3500 * index + 1036]
    plain, offset = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = [model.alphabet.index(letter) for letter in text[offset:offset + length]]
        offset += length
    characters = sorted({x for row in plain.values() for x in row})
    rng = random.Random(seed)
    for attempt in range(100):
        a, b = rng.randrange(1, 83), rng.randrange(83)
        permutation = [(a * i + b) % 83 for i in range(83)]
        remaining, cycles = set(range(83)), []
        while remaining:
            component, position = [], min(remaining)
            while position not in component:
                component.append(position)
                position = permutation[position]
            remaining -= set(component)
            cycles.append(component)
        other_cycles = [component for component in cycles if 0 not in component]
        if len(other_cycles) > len(characters):
            continue
        forbidden = permutation.index(0)
        heads = [rng.choice(component) for component in other_cycles]
        available = [head for head in range(83) if head != forbidden and head not in heads]
        heads += rng.sample(available, len(characters) - len(heads))
        rng.shuffle(heads)
        assignment = dict(zip(characters, heads))
        coded = {name: [assignment[x] for x in plain[name]] for name in NAMES}
        raw = {name: encode(coded[name], a, b)[0] for name in NAMES}
        if len({x for row in raw.values() for x in row}) != 83:
            continue
        assert not any(x == y for row in raw.values() for x, y in zip(row, row[1:]))
        key = {'a': a, 'b': b, 'character_to_head': [[c, assignment[c]] for c in characters]}
        return raw, coded, plain, key, attempt + 1
    raise AssertionError('unexpected plant conditioning limit')


def predict(prefix, true_input_suffix, base):
    permutation = [(base['a'] * i + base['b']) % 83 for i in range(83)]
    state = list(range(83))
    for card in prefix:
        state = [state[index] for index in permutation]
        head = state.index(card)
        state[0], state[head] = state[head], state[0]
    return encode(true_input_suffix, base['a'], base['b'], initial=state)[0]


def main():
    target = ROOT / 'results/affine_top_swap.json'
    report = json.loads(target.read_text(encoding='utf-8'))
    assert report['run_status'] == 'finished; independent audit pending'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    audit = {'schema': 'eyes-affine-top-swap-independent-audit-v1',
        'result_sha256': file_hash(target), 'checker_sha256': file_hash(Path(__file__)),
        'imported_scalar_checker_sha256': file_hash(ROOT / 'experiments/homophonic_language/check.py'),
        'mechanical_recoveries': 0, 'exact_synthetic_forecast_cells': 0, 'plants': {}, 'datasets': {}}
    for mode_index, mode in enumerate(MODES):
        model = ScalarModel(mode)
        seed = SEED + mode_index * 10_000
        audit['plants'][mode] = []
        for index, planted in enumerate(report['plants'][mode]):
            data, coded, plain, key, attempts = regenerate(model, index, seed + 100 + index)
            assert key == planted['true_key'] and digest(key) == planted['true_key_sha256']
            assert digest(data) == planted['raw_sha256'] and digest(coded) == planted['coded_sha256']
            assert digest(plain) == planted['plaintext_sha256'] and attempts == planted['key_draws']
            verify_scan(data, planted['scan'])
            base = planted['scan'].get('selected_base')
            predictions, correct, total = {}, 0, 0
            if base:
                for name in NAMES:
                    at = 2 * len(data[name]) // 3
                    predictions[name] = predict(data[name][:at], coded[name][at:], base)
                    correct += sum(x == y for x, y in zip(predictions[name], data[name][at:]))
                    total += len(predictions[name])
            assert planted['frozen_known_input_forecast'] == {'correct': correct, 'cells': total, 'sha256': digest(predictions)}
            expected_pass = bool(base and base['a'] == key['a'] and base['b'] == key['b'] and correct == total == 348)
            assert expected_pass == planted['mechanical_passed']
            item = {'mechanical_passed': expected_pass, 'forecast_correct': correct, 'forecast_cells': total}
            if expected_pass:
                audit['mechanical_recoveries'] += 1
                audit['exact_synthetic_forecast_cells'] += correct
                assert decode(data, base) == coded
                fitted = planted['language_fit']
                verified = verify_fit(fitted, coded, model)
                if fitted['status'] == 'HEURISTIC_CANDIDATE':
                    key_map = fitted['mapping']
                    counters = {'training': [0, 0], 'suffix': [0, 0]}
                    for name in NAMES:
                        for position, head in enumerate(coded[name]):
                            section = 'training' if position < 2 * len(coded[name]) // 3 else 'suffix'
                            counters[section][0] += int(key_map[head] == plain[name][position])
                            counters[section][1] += 1
                    accuracy = {name: n / total for name, (n, total) in counters.items()}
                    assert accuracy == planted['language_accuracy']
                    passed = min(accuracy.values()) >= 0.90 and verified['training_constant_margin'] > 0 and verified['suffix_constant_margin'] > 0
                    assert passed == planted['language_passed']
                    verified['accuracy'] = accuracy
                item['language'] = verified
            audit['plants'][mode].append(item)
        print(mode, 'independent mechanical and known-input forecast checks complete', flush=True)
    assert report['mechanical_gate_passed'] == (audit['mechanical_recoveries'] == 8)
    if report['mechanical_gate_passed']:
        assert audit['exact_synthetic_forecast_cells'] == 2784
        datasets = [('real', corpus)]
        for index in range(8):
            rho = random.Random(SEED + 400 + index).sample(range(83), 83)
            datasets.append(('control_' + str(index), {name: [rho[x] for x in corpus[name]] for name in NAMES}))
        for label, data in datasets:
            item = report['datasets'][label]
            assert digest(data) == item['raw_sha256']
            survivors = verify_scan(data, item['scan'])
            verified = {'training_survivors': survivors, 'keys_examined': 6806,
                        'ordered_rejection_transcript_verified': True}
            if survivors:
                coded = decode(data, item['scan']['selected_base'])
                assert digest(coded) == item['scan']['full_selector_sha256']
                train = {h for name in NAMES for h in coded[name][:2 * len(coded[name]) // 3]}
                suffix = {h for name in NAMES for h in coded[name][2 * len(coded[name]) // 3:]}
                assert sorted(train) == item['scan']['training_selectors']
                assert sorted(suffix) == item['scan']['suffix_selectors']
                assert sorted(suffix - train) == item['scan']['new_suffix_selectors']
                assert len(train | suffix) == item['scan']['full_selector_count']
                verified['language'] = {mode: verify_fit(fitted, coded, ScalarModel(mode))
                                       for mode, fitted in item['language_fits'].items()}
            else:
                assert not item['language_fits']
            audit['datasets'][label] = verified
            print(label, 'independent exhaustive bases checked; survivors=', survivors, flush=True)
    else:
        assert 'datasets' not in report
    output = ROOT / 'results/affine_top_swap_audit.json'
    output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Audit:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
