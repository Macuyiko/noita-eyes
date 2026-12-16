"""Three frozen state layers before the independently calibrated language fitter."""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'experiments/homophonic_language'))
from eyes import NAMES, load_corpus, validate
from language import MODES, build_model, digest, file_hash, monogram_table
from experiments.homophonic_language.run import (
    fit, evaluate, sanity, chunks, accuracies, control, layout, anneal,
)

import numpy as np
import numba

SEED = 2026102706
CODECS = ('delta83', 'move_front', 'move_back')


def encode(codes, codec):
    output = []
    previous = 0
    deck = list(range(83))
    for code in codes:
        assert 0 <= code < 83
        if codec == 'delta83':
            card = (previous + code) % 83
            previous = card
        else:
            card = deck.pop(code)
            if codec == 'move_front':
                deck.insert(0, card)
            elif codec == 'move_back':
                deck.append(card)
            else:
                raise ValueError('unknown codec')
        output.append(card)
    return output


def transform(corpus, codec):
    result = {}
    for name in NAMES:
        previous = 0
        deck = list(range(83))
        codes = []
        for card in corpus[name]:
            if codec == 'delta83':
                code = (card - previous) % 83
                previous = card
            else:
                code = deck.index(card)
                deck.pop(code)
                if codec == 'move_front':
                    deck.insert(0, card)
                elif codec == 'move_back':
                    deck.append(card)
                else:
                    raise ValueError('unknown codec')
            codes.append(code)
        assert encode(codes, codec) == corpus[name]
        result[name] = codes
    return result


def plant(model, lengths, codec, index, seed):
    reserved = model['values'][8 * len(model['values']) // 10:]
    plain = chunks(reserved[6000 + 3000 * index:6000 + 3000 * index + 1036], lengths)
    frequencies = Counter(value for row in plain.values() for value in row)
    groups = [int(frequencies[i] > 0) for i in range(model['size'])]
    while sum(groups) < 82:
        choices = [i for i in range(model['size']) if groups[i] < frequencies[i]]
        selected = max(choices, key=lambda i: (frequencies[i] / (groups[i] + 1), -i))
        groups[selected] += 1
    rng = random.Random(seed)
    labels = list(range(82)) if codec == 'move_back' else list(range(1, 83))
    rng.shuffle(labels)
    pools, mapping, offset = [], [0] * 83, 0
    for letter, size in enumerate(groups):
        pool = labels[offset:offset + size]
        pools.append(pool)
        for code in pool:
            mapping[code] = letter
        offset += size
    assert offset == 82
    for attempt in range(100):
        codes = {name: [rng.choice(pools[letter]) for letter in plain[name]] for name in NAMES}
        cipher = {name: encode(codes[name], codec) for name in NAMES}
        if (len({x for row in codes.values() for x in row}) == 82
                and len({x for row in cipher.values() for x in row}) == 83):
            validate(cipher)
            assert not any(a == b for row in cipher.values() for a, b in zip(row, row[1:]))
            assert transform(cipher, codec) == codes
            return cipher, codes, plain, mapping, attempt + 1
    raise RuntimeError('full-alphabet synthetic carrier limit')


def main():
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    receipt_path = ROOT / 'experiments/homophonic_language/resources/receipt.json'
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    models = {mode: build_model(mode) for mode in MODES}
    for mode, model in models.items():
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
    output = ROOT / 'results/stream_codecs.json'
    dependency = ROOT / 'experiments/homophonic_language'
    report = {'schema': 'eyes-three-stream-codecs-language-v1', 'seed': SEED,
        'coordinates': 'zero-based, header-inclusive, half-open', 'total_symbols_loaded': 1036,
        'lengths': lengths, 'versions': {'numpy': np.__version__, 'numba': numba.__version__},
        'budget_per_combination_fit': {'restarts': 8, 'proposals_per_restart': 250_000, 'seconds': 600},
        'feature_selection_bits': math.log2(3), 'alphabet_selection_bits': 2,
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'PROTOCOL.md',
            dependency / 'run.py', dependency / 'language.py', receipt_path,
            dependency / 'resources/en.txt', dependency / 'resources/fi.txt')},
        'limitations': ['State layers, numeric initial order, languages and homophony are hypotheses.',
            'All real cells previously inspected; retrospective suffixes, no blind historical holdout.',
            'Heuristic failure is UNKNOWN, not a language/cipher exclusion.',
            'A code-to-letter map leaves carrier choices and historical provenance unidentified.',
            'Shared raw renaming controls preserve within-panel patterns/openings, not every literal cross-copy.'],
        'combinations': {}, 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    warm = [np.arange(8, dtype=np.int64)]
    grams, counts, affected, sizes = layout(warm)
    model = models[MODES[0]]
    anneal(grams, counts, affected, sizes, model['quad_scores'],
           monogram_table(8, model['unigrams']), model['unigrams'], 16, SEED)
    controls = [control(corpus, SEED + 400 + i) for i in range(8)]
    for feature_index, codec in enumerate(CODECS):
        derived = transform(corpus, codec)
        derived_controls = [transform(data, codec) for data in controls]
        for mode_index, mode in enumerate(MODES):
            model = models[mode]
            seed = SEED + feature_index * 100_000 + mode_index * 10_000
            label = codec + ':' + mode
            info = {'codec': codec, 'mode': mode, 'alphabet': model['alphabet'],
                'model_sha256': model['model_sha256'], 'derived_target_sha256': digest(derived),
                'observed_codes': sorted({x for row in derived.values() for x in row}),
                'mapping_cost_bits': 83 * math.log2(model['size']),
                'sanity': sanity(model, lengths, seed), 'recovery': [], 'admitted': False}
            report['combinations'][label] = info
            save()
            if not info['sanity']['passed']:
                info['gate_failure'] = 'degenerate language objective'
                save()
                continue
            passed = True
            for index in range(2):
                raw, coded, plain, key, attempts = plant(model, lengths, codec, index, seed + 100 + index)
                fitted = evaluate(fit(coded, model, seed + 100 + index), coded, model)
                accuracy = accuracies(fitted, coded, plain)
                good = (min(accuracy.values()) >= 0.90 and fitted['status'] == 'HEURISTIC_CANDIDATE'
                    and fitted['training_score']['total'] > fitted['constant_baselines']['training_best']
                    and fitted['suffix_score']['total'] > fitted['constant_baselines']['suffix_best'])
                info['recovery'].append({'seed': seed + 100 + index, 'accuracy': accuracy, 'passed': good,
                    'raw_synthetic_sha256': digest(raw), 'coded_synthetic_sha256': digest(coded),
                    'plaintext_sha256': digest(plain), 'planted_mapping': key,
                    'planted_key_sha256': digest(key), 'carrier_attempts': attempts, 'fit': fitted})
                passed &= good
                save()
                print(label, 'plant', index, accuracy, 'passed=', good, flush=True)
            if not passed:
                info['gate_failure'] = 'planted recovery below frozen threshold'
                save()
                continue
            info['admitted'] = True
            info['real'] = evaluate(fit(derived, model, seed + 300), derived, model)
            info['controls'] = []
            save()
            for index, coded in enumerate(derived_controls):
                fitted = evaluate(fit(coded, model, seed + 500 + index), coded, model)
                info['controls'].append(dict(fitted, raw_corpus_sha256=digest(controls[index]),
                                              coded_corpus_sha256=digest(coded)))
                save()
            print(label, 'real/control fits complete', flush=True)
    report['run_status'] = 'finished; independent audit pending'
    save()
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
