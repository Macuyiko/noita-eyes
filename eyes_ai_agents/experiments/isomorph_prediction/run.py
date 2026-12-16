"""Audit whether isomorph composition predicts anything independent."""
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
CORPUS_HASH = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pattern(word):
    seen = {}
    return [seen.setdefault(x, len(seen)) for x in word]


def scan(pairs):
    """Exact partial bijection, retaining two source indices on contradiction."""
    forward, reverse = {}, {}
    for index, (a, b) in enumerate(pairs):
        for kind, table, key, image in (('same_input_different_output', forward, a, b),
                                        ('same_output_different_input', reverse, b, a)):
            if key in table and table[key][0] != image:
                return {'compatible': False, 'conflict': {'kind': kind, 'first_pair': table[key][1],
                                                          'second_pair': index}}
        forward[a] = (b, forward.get(a, (None, index))[1])
        reverse[b] = (a, reverse.get(b, (None, index))[1])
    return {'compatible': True, 'mapping': sorted([a, value[0]] for a, value in forward.items())}


def frozen(pairs, training_count):
    fit = scan(pairs[:training_count])
    if not fit['compatible']:
        return {'training': fit, 'evaluation': None, 'status': 'REJECTED_ON_TRAINING;no_frozen_map'}
    forward = dict(fit['mapping'])
    reverse = {b: a for a, b in fit['mapping']}
    rows = []
    for a, b in pairs[training_count:]:
        if (a in forward and forward[a] != b) or (b in reverse and reverse[b] != a):
            rows.append('CONFLICT')
        elif a in forward:
            rows.append('FORCED_MATCH')
        else:
            rows.append('UNKNOWN')
    return {'training': fit, 'evaluation': rows, 'status': 'FROZEN_PARTIAL_MAP_CHECKED'}


def capabilities():
    permutations = list(itertools.permutations(range(3)))
    composition_count = 0
    for middle in itertools.product(range(3), repeat=4):
        for left in permutations:
            for right in permutations:
                a = [left[x] for x in middle]
                c = [right[x] for x in middle]
                assert pattern(a) == pattern(middle) == pattern(c)
                composition_count += 1
    assert composition_count == 2916
    negative = ([0, 1, 0, 2], [1, 2, 1, 0], [0, 1, 2, 0])
    assert pattern(negative[0]) == pattern(negative[1])
    assert pattern(negative[1]) != pattern(negative[2]) and pattern(negative[0]) != pattern(negative[2])
    # Every subset of the9possible directed label pairs, checked against6completions.
    all_pairs = list(itertools.product(range(3), repeat=2))
    tiny = []
    for mask in range(1 << 9):
        pairs = [pair for i, pair in enumerate(all_pairs) if mask & (1 << i)]
        completions = [list(p) for p in permutations if all(p[a] == b for a, b in pairs)]
        assert scan(pairs)['compatible'] == bool(completions)
        tiny.append(len(completions))
    rng = random.Random(SEED)
    dense = []
    for index in range(16):
        permutation = rng.sample(range(83), 83)
        training = [(x, permutation[x]) for x in rng.sample(range(83), 83)]
        evaluation = [(permutation[x], permutation[permutation[x]]) for x in range(83)]
        result = frozen(training + evaluation, 83)
        assert result['evaluation'] == ['FORCED_MATCH'] * 83
        broken = evaluation.copy()
        a, b = broken[index]
        broken[index] = (a, (b + 1) % 83)
        bad = frozen(training + broken, 83)
        assert bad['evaluation'].count('CONFLICT') == 1 and bad['evaluation'][index] == 'CONFLICT'
        certificate = scan(training + broken)
        assert not certificate['compatible']
        dense.append({'permutation_sha256': digest(permutation), 'predicted_pairs': 83,
                      'injected_evaluation_index': index, 'negative_certificate': certificate['conflict']})
    return {'composition_cases': composition_count, 'negative_words': negative,
            'tiny_completion_counts': tiny, 'dense_forecast_and_negative': dense, 'passed': True}


def observations(corpus):
    row = corpus['W1']
    pairs = [(row[33 + i], row[63 + i]) for i in range(40)]
    local = scan(pairs[:33])
    assert local['compatible']
    extension = scan(pairs)
    assert not extension['compatible']
    first_failure = extension['conflict']['second_pair']
    paths = [[['W1', 33 + i, row[33 + i]], ['W1', 63 + i, row[63 + i]],
              ['W1', 93 + i, row[93 + i]]] for i in range(3)]
    assert pattern(row[33:36]) == pattern(row[63:66]) == pattern(row[93:96])
    global_pairs = [(row[i], row[i + 30]) for i in range(1, 73)]
    return {'local_relation': ['W1', 33, 'W1', 63, 33], 'local_mapping': local['mapping'],
            'local_maximal_length': first_failure, 'first_extension_conflict': extension['conflict'],
            'local_pair_coordinates': [[33 + i, 63 + i] for i in range(40)],
            'composite_relation': ['W1', 33, 'W1', 93, 3], 'entailed_composite_paths': paths,
            'composite_isomorphic': True, 'independent_composite_tests': 0,
            'global_relation': ['W1', 1, 'W1', 31, 72], 'global_full': scan(global_pairs),
            'global_frozen': frozen(global_pairs, 30),
            'three_body_block_patterns': [pattern(row[start:start + 30]) for start in (1, 31, 61)]}


def signature(info):
    result = {key: value for key, value in info.items()
              if key not in ('local_mapping', 'entailed_composite_paths')}
    result['global_full'] = {key: value for key, value in info['global_full'].items() if key != 'mapping'}
    result['global_frozen'] = dict(info['global_frozen'])
    result['global_frozen']['training'] = {key: value for key, value in info['global_frozen']['training'].items()
                                           if key != 'mapping'}
    return digest(result)


def main():
    gates = capabilities()
    path = ROOT / 'data/corpus.json'
    assert file_hash(path) == CORPUS_HASH
    data = json.loads(path.read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert set(sum((corpus[name] for name in NAMES), [])) == set(range(83))
    real = observations(corpus)
    controls = []
    for index in range(16):
        permutation = random.Random(SEED + 400 + index).sample(range(83), 83)
        changed = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        result = observations(changed)
        assert signature(result) == signature(real)
        controls.append({'seed': SEED + 400 + index, 'permutation_sha256': digest(permutation),
                         'raw_sha256': digest(changed), 'invariant_signature_sha256': signature(result)})
    report = {'schema': 'eyes-isomorph-prediction-audit-v1', 'seed': SEED, 'key': None,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in
                         (path, HERE / 'PROTOCOL.md', HERE / 'sources.json', Path(__file__))},
              'capability_checks': gates, 'real': real, 'invariance_controls': controls,
              'limitations': ['Composition is logically entailed,not independent evidence of repeated plaintext.',
                              'Global30shift excludes only the named fixed full-W1body bijection,not allperiodic ciphers.',
                              'Local isomorphism remains observed; no letter,key,mechanism or plaintext identified.',
                              'Global renaming invariance is not statistical significance; all data previously exposed.']}
    output = ROOT / 'results/isomorph_prediction.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Local W1 shift30 maximal length:', real['local_maximal_length'])
    print('Composition length3 necessarily entailed; independent tests:0')
    print('Full-body shift30 map:', real['global_full'])
    print('Frozen evaluation status:', real['global_frozen']['status'])
    print('Report SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
