"""Independent pairwise equality and tiny exhaustive completion checker."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102719


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def isomorphic(left, right):
    return len(left) == len(right) and all((left[i] == left[j]) == (right[i] == right[j])
                                           for i in range(len(left)) for j in range(i))


def scan(pairs):
    for second, (a, b) in enumerate(pairs):
        repeated_input = [first for first in range(second) if pairs[first][0] == a and pairs[first][1] != b]
        repeated_output = [first for first in range(second) if pairs[first][1] == b and pairs[first][0] != a]
        if repeated_input or repeated_output:
            kind = 'same_input_different_output' if repeated_input else 'same_output_different_input'
            first = (repeated_input or repeated_output)[0]
            return {'compatible': False, 'conflict': {'kind': kind, 'first_pair': first, 'second_pair': second}}
    return {'compatible': True, 'mapping': [list(pair) for pair in sorted(set(pairs))]}


def frozen(pairs, count):
    fit = scan(pairs[:count])
    if not fit['compatible']:
        return {'training': fit, 'evaluation': None, 'status': 'REJECTED_ON_TRAINING;no_frozen_map'}
    evaluation = []
    for a, b in pairs[count:]:
        if any((a == x and b != y) or (b == y and a != x) for x, y in pairs[:count]):
            evaluation.append('CONFLICT')
        elif (a, b) in pairs[:count]:
            evaluation.append('FORCED_MATCH')
        else:
            evaluation.append('UNKNOWN')
    return {'training': fit, 'evaluation': evaluation, 'status': 'FROZEN_PARTIAL_MAP_CHECKED'}


def pattern(word):
    order = list(dict.fromkeys(word))
    return [order.index(x) for x in word]


def capabilities(stored):
    permutations = list(itertools.permutations(range(3)))
    count = 0
    for middle in itertools.product(range(3), repeat=4):
        for left in permutations:
            for right in permutations:
                a, c = [left[x] for x in middle], [right[x] for x in middle]
                assert isomorphic(a, middle) and isomorphic(middle, c) and isomorphic(a, c)
                count += 1
    assert count == stored['composition_cases'] == 2916
    a, b, c = stored['negative_words']
    assert isomorphic(a, b) and not isomorphic(b, c) and not isomorphic(a, c)
    assert len(stored['tiny_completion_counts']) == 512
    options = list(itertools.product(range(3), repeat=2))
    for mask, expected in enumerate(stored['tiny_completion_counts']):
        pairs = [pair for i, pair in enumerate(options) if mask & (1 << i)]
        completions = sum(all(permutation[a] == b for a, b in pairs) for permutation in permutations)
        assert completions == expected and bool(completions) == scan(pairs)['compatible']
    rng = random.Random(SEED)
    assert len(stored['dense_forecast_and_negative']) == 16
    for index, record in enumerate(stored['dense_forecast_and_negative']):
        permutation = rng.sample(range(83), 83)
        train = [(x, permutation[x]) for x in rng.sample(range(83), 83)]
        evaluation = [(permutation[x], permutation[permutation[x]]) for x in range(83)]
        assert record['permutation_sha256'] == digest(permutation) and record['predicted_pairs'] == 83
        assert frozen(train + evaluation, 83)['evaluation'] == ['FORCED_MATCH'] * 83
        a, b = evaluation[index]
        evaluation[index] = (a, (b + 1) % 83)
        actual = frozen(train + evaluation, 83)['evaluation']
        assert actual.count('CONFLICT') == 1 and actual[index] == 'CONFLICT'
        assert record['injected_evaluation_index'] == index
        assert scan(train + evaluation)['conflict'] == record['negative_certificate']
    assert stored['passed']


def observations(corpus):
    row = corpus['W1']
    local = [(row[33 + i], row[63 + i]) for i in range(40)]
    assert isomorphic(row[33:66], row[63:96])
    conflict = scan(local)['conflict']
    extent = conflict['second_pair']
    assert isomorphic(row[33:33 + extent], row[63:63 + extent])
    assert not isomorphic(row[33:34 + extent], row[63:64 + extent])
    paths = [[['W1', 33 + i, row[33 + i]], ['W1', 63 + i, row[63 + i]],
              ['W1', 93 + i, row[93 + i]]] for i in range(3)]
    # Every path edge is already one of the local generator's33pairs.
    for path in paths:
        assert (path[0][1], path[1][1]) in [(33 + i, 63 + i) for i in range(33)]
        assert (path[1][1], path[2][1]) in [(33 + i, 63 + i) for i in range(33)]
    assert isomorphic(row[33:36], row[93:96])
    global_pairs = [(row[i], row[i + 30]) for i in range(1, 73)]
    return {'local_relation': ['W1', 33, 'W1', 63, 33], 'local_mapping': scan(local[:33])['mapping'],
            'local_maximal_length': extent, 'first_extension_conflict': conflict,
            'local_pair_coordinates': [[33 + i, 63 + i] for i in range(40)],
            'composite_relation': ['W1', 33, 'W1', 93, 3], 'entailed_composite_paths': paths,
            'composite_isomorphic': True, 'independent_composite_tests': 0,
            'global_relation': ['W1', 1, 'W1', 31, 72], 'global_full': scan(global_pairs),
            'global_frozen': frozen(global_pairs, 30),
            'three_body_block_patterns': [pattern(row[start:start + 30]) for start in (1, 31, 61)]}


def invariant_signature(info):
    result = {key: value for key, value in info.items()
              if key not in ('local_mapping', 'entailed_composite_paths')}
    result['global_full'] = {key: value for key, value in info['global_full'].items() if key != 'mapping'}
    result['global_frozen'] = dict(info['global_frozen'])
    result['global_frozen']['training'] = {key: value for key, value in info['global_frozen']['training'].items()
                                           if key != 'mapping'}
    return digest(result)


def main():
    path = ROOT / 'results/isomorph_prediction.json'
    report = json.loads(path.read_text())
    assert report['seed'] == SEED and report['key'] is None and report['analysis_symbols_loaded'] == 1036
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert set(sum((corpus[name] for name in NAMES), [])) == set(range(83))
    capabilities(report['capability_checks'])
    actual = observations(corpus)
    assert actual == report['real']
    assert len(report['invariance_controls']) == 16
    for index, stored in enumerate(report['invariance_controls']):
        seed = SEED + 400 + index
        permutation = random.Random(seed).sample(range(83), 83)
        changed = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        assert stored['seed'] == seed and stored['permutation_sha256'] == digest(permutation)
        assert stored['raw_sha256'] == digest(changed)
        assert stored['invariant_signature_sha256'] == invariant_signature(observations(changed)) == invariant_signature(actual)
    audit = {'schema': 'eyes-isomorph-prediction-independent-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)), 'composition_cases': 2916,
             'tiny_completion_cases': 512, 'dense_forecasts': 16 * 83, 'injected_negatives': 16,
             'invariance_controls': 16, 'source_conflicts_and_composition_paths_verified': True,
             'key': None, 'scope': 'Logical independence/source-clue audit,not a cipher or plaintext recovery.'}
    output = ROOT / 'results/isomorph_prediction_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent pairwise equality/source-conflict/composition/gate/control audit')
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
