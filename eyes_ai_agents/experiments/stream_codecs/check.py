"""Independent position-table codec replay and scalar language audit."""
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.check import (
    ScalarModel, MODES, NAMES, LENGTHS, digest, file_hash, same_scores, verify_fit, control,
)

SEED = 2026102706
CODECS = ('delta83', 'move_front', 'move_back')


def update_positions(positions, card, rank, codec):
    if codec == 'move_front':
        for label in range(83):
            if positions[label] < rank:
                positions[label] += 1
        positions[card] = 0
    elif codec == 'move_back':
        for label in range(83):
            if positions[label] > rank:
                positions[label] -= 1
        positions[card] = 82
    else:
        raise ValueError(codec)


def derive(raw, codec):
    result = {}
    for name in NAMES:
        previous = 0
        positions = list(range(83))
        row = []
        for card in raw[name]:
            if codec == 'delta83':
                row.append((card - previous + 83) % 83)
                previous = card
            else:
                rank = positions[card]
                row.append(rank)
                update_positions(positions, card, rank, codec)
        result[name] = row
    return result


def inverse(codes, codec):
    result = {}
    for name in NAMES:
        positions = list(range(83))
        previous = 0
        row = []
        for rank in codes[name]:
            if codec == 'delta83':
                previous = (previous + rank) % 83
                card = previous
            else:
                card = positions.index(rank)
                update_positions(positions, card, rank, codec)
            row.append(card)
        result[name] = row
    return result


def regenerate(model, codec, index, seed):
    reserved = model.text[8 * len(model.text) // 10:]
    text = reserved[6000 + 3000 * index:6000 + 3000 * index + 1036]
    plain, offset = {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = [model.alphabet.index(letter) for letter in text[offset:offset + length]]
        offset += length
    frequencies = Counter(x for row in plain.values() for x in row)
    groups = [int(frequencies[x] > 0) for x in range(len(model.alphabet))]
    while sum(groups) < 82:
        candidates = [x for x in range(len(groups)) if groups[x] < frequencies[x]]
        selected = max(candidates, key=lambda x: (frequencies[x] / (groups[x] + 1), -x))
        groups[selected] += 1
    labels = list(range(82)) if codec == 'move_back' else list(range(1, 83))
    rng = random.Random(seed)
    rng.shuffle(labels)
    pools, mapping, offset = [], [0] * 83, 0
    for letter, count in enumerate(groups):
        pool = labels[offset:offset + count]
        pools.append(pool)
        for code in pool:
            mapping[code] = letter
        offset += count
    for attempt in range(100):
        coded = {name: [rng.choice(pools[letter]) for letter in plain[name]] for name in NAMES}
        raw = inverse(coded, codec)
        if len({x for row in coded.values() for x in row}) == 82 and len({x for row in raw.values() for x in row}) == 83:
            assert derive(raw, codec) == coded
            assert not any(a == b for row in raw.values() for a, b in zip(row, row[1:]))
            return raw, coded, plain, mapping, attempt + 1
    raise AssertionError('synthetic full-alphabet gate unexpectedly fails')


def main():
    target = ROOT / 'results/stream_codecs.json'
    report = json.loads(target.read_text(encoding='utf-8'))
    assert report['run_status'] == 'finished; independent audit pending'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    raw = json.loads((ROOT / 'data/corpus.json').read_text())
    assert raw['schema'] == 'eyes-full-ciphertext-v1'
    corpus = raw['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS
    assert sum(map(len, corpus.values())) == 1036
    models = {mode: ScalarModel(mode) for mode in MODES}
    controls = [control(corpus, SEED + 400 + i) for i in range(8)]
    audit = {'schema': 'eyes-three-stream-codecs-independent-audit-v1',
             'result_sha256': file_hash(target), 'checker_sha256': file_hash(Path(__file__)),
             'imported_scalar_checker_sha256': file_hash(ROOT / 'experiments/homophonic_language/check.py'),
             'invariance_scope': 'arbitrary renaming of derived code labels only, not raw stateful codec labels',
             'combinations': {}}
    for feature_index, codec in enumerate(CODECS):
        derived = derive(corpus, codec)
        assert inverse(derived, codec) == corpus
        for mode_index, mode in enumerate(MODES):
            label = codec + ':' + mode
            info, model = report['combinations'][label], models[mode]
            seed = SEED + 100_000 * feature_index + 10_000 * mode_index
            assert digest(derived) == info['derived_target_sha256']
            assert sorted({x for row in derived.values() for x in row}) == info['observed_codes']
            assert model.alphabet == info['alphabet']
            item = {'admitted': info['admitted'], 'codec_inverse_verified': True, 'recovery': []}
            reserved_text = model.text[7 * len(model.text) // 10:8 * len(model.text) // 10][:1036]
            segments, offset = [], 0
            for length in LENGTHS:
                segments.append(reserved_text[offset:offset + length])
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
            for index, planted in enumerate(info['recovery']):
                raw, coded, plain, mapping, attempts = regenerate(model, codec, index, seed + 100 + index)
                assert digest(raw) == planted['raw_synthetic_sha256']
                assert digest(coded) == planted['coded_synthetic_sha256']
                assert digest(plain) == planted['plaintext_sha256']
                assert mapping == planted['planted_mapping'] and digest(mapping) == planted['planted_key_sha256']
                assert attempts == planted['carrier_attempts']
                verified = verify_fit(planted['fit'], coded, model)
                if planted['fit']['status'] == 'HEURISTIC_CANDIDATE':
                    key = planted['fit']['mapping']
                    counters = {'training': [0, 0], 'suffix': [0, 0]}
                    for name in NAMES:
                        for position, code in enumerate(coded[name]):
                            section = 'training' if position < 2 * len(coded[name]) // 3 else 'suffix'
                            counters[section][0] += int(key[code] == plain[name][position])
                            counters[section][1] += 1
                    accuracy = {name: correct / total for name, (correct, total) in counters.items()}
                    assert accuracy == planted['accuracy']
                    verified['accuracy'] = accuracy
                    assert planted['passed'] == (
                        min(accuracy.values()) >= 0.90 and verified['training_constant_margin'] > 0
                        and verified['suffix_constant_margin'] > 0)
                else:
                    assert not planted['passed']
                verified['gate_passed'] = planted['passed']
                item['recovery'].append(verified)
            if info['admitted']:
                assert len(info['recovery']) == 2 and all(x['passed'] for x in info['recovery'])
                item['real'] = verify_fit(info['real'], derived, model)
                item['controls'] = []
                assert len(info['controls']) == 8
                for index, fitted in enumerate(info['controls']):
                    coded = derive(controls[index], codec)
                    assert inverse(coded, codec) == controls[index]
                    assert digest(controls[index]) == fitted['raw_corpus_sha256']
                    assert digest(coded) == fitted['coded_corpus_sha256']
                    item['controls'].append(verify_fit(fitted, coded, model))
            else:
                assert 'real' not in info and 'controls' not in info
                item['gate_failure'] = info.get('gate_failure')
            audit['combinations'][label] = item
            print(label, 'independent codec/score/gate audit verified; admitted=', info['admitted'], flush=True)
    output = ROOT / 'results/stream_codecs_audit.json'
    output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Audit:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
