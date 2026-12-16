"""Independent N19 bitset closure and source-grounded forest verification."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
WINDOWS = (('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33),
           ('E4', 68, 'W4', 71, 34))
SEED = 2026102718


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def closure(size, pairs):
    reach = [1 << i for i in range(size)]
    for a, b in pairs:
        reach[a] |= 1 << b
        reach[b] |= 1 << a
    for k in range(size):
        for i in range(size):
            if reach[i] & (1 << k):
                reach[i] |= reach[k]
    groups = sorted({tuple(i for i in range(size) if row & (1 << i)) for row in reach})
    assert all(reach[a] == reach[b] for group in groups for a in group for b in group)
    return [list(group) for group in groups], reach


def check_capabilities(stored):
    rng = random.Random(SEED)
    assert stored['passed'] and len(stored['tiny_exhaustive']) == 64
    for record in stored['tiny_exhaustive']:
        pairs = [[rng.randrange(4), rng.randrange(4)] for _ in range(rng.randrange(13))]
        assert pairs == record['pairs']
        components, reach = closure(4, pairs)
        assert record['components'] == components
        good = []
        for assignment in itertools.product(range(2), repeat=4):
            valid = all(assignment[a] == assignment[b] for a, b in pairs)
            factors = all(assignment[a] == assignment[b] for a in range(4)
                          for b in range(4) if reach[a] & (1 << b))
            assert factors == valid
            if valid:
                good.append(assignment)
        assert len(good) == record['valid_maps'] == 2 ** len(components)
        assert digest(good) == record['accepted_sha256']
    assert len(stored['dense_recovery_and_negative']) == 16
    for record in stored['dense_recovery_and_negative']:
        count = rng.randint(2, 28)
        values = rng.sample(range(83), 83)
        groups = [sorted(values[i::count]) for i in range(count)]
        pairs = [(a, b) for group in groups for a, b in zip(group, group[1:])]
        rng.shuffle(pairs)
        actual, _ = closure(83, pairs)
        assert actual == sorted(groups)
        assert record['group_count'] == count and digest(actual) == record['groups_sha256']
        assert digest(pairs) == record['pairs_sha256']
        negative = [groups[0][0], groups[1][0]]
        assert record['injected_negative'] == negative
        merged, _ = closure(83, pairs + [negative])
        assert merged == sorted([sorted(groups[0] + groups[1])] + groups[2:])
        assert digest(merged) == record['merged_sha256']


def source_edges(corpus, subset):
    records = []
    for relation, (first, start, second, other, length) in enumerate(WINDOWS):
        if subset & (1 << relation):
            for offset in range(length):
                a, b = start + offset, other + offset
                training = a < len(corpus[first]) * 2 // 3 and b < len(corpus[second]) * 2 // 3
                records.append({'relation': relation, 'offset': offset, 'source': [first, a],
                                'target': [second, b], 'labels': [corpus[first][a], corpus[second][b]],
                                'split': 'training' if training else 'evaluation'})
    return records


def describe(corpus, edges):
    groups, reach = closure(83, [row['labels'] for row in edges])
    representatives = {x: group[0] for group in groups for x in group}
    streams = {name: [representatives[x] for x in corpus[name]] for name in NAMES}
    return {'components': groups, 'component_count': len(groups),
            'component_sizes_descending': sorted([len(group) for group in groups], reverse=True),
            'character_count_upper_bound': len(groups),
            'number_of_maps_to_K_characters': f'K^{len(groups)}', 'class_streams': streams,
            'forced_adjacent_equal_pairs': {name: sum(row[i] == row[i - 1] for i in range(1, len(row)))
                                            for name, row in streams.items()}}, reach


def verify_forest(stored, expected, edges):
    actual = dict(stored)
    forest = actual.pop('spanning_forest')
    assert actual == expected
    assert len(forest) == 83 - expected['component_count']
    partial = []
    for record in forest:
        assert record in edges
        a, b = record['labels']
        _, reach = closure(83, partial)
        assert not reach[a] & (1 << b), 'certificate must be acyclic'
        partial.append((a, b))
    groups, _ = closure(83, partial)
    assert groups == expected['components'], 'certificate must span every component'


def analyze(corpus, subset, stored=None):
    edges = source_edges(corpus, subset)
    train = [row for row in edges if row['split'] == 'training']
    evaluation = [row for row in edges if row['split'] == 'evaluation']
    training, reach = describe(corpus, train)
    full, _ = describe(corpus, edges)
    forced = [i for i, row in enumerate(evaluation) if reach[row['labels'][0]] & (1 << row['labels'][1])]
    result = {'subset': subset, 'hypotheses': [i for i in range(3) if subset & (1 << i)],
              'edge_records': edges, 'training_edge_count': len(train), 'evaluation_edge_count': len(evaluation),
              'training': training, 'full': full, 'evaluation_pairs_already_forced': len(forced),
              'evaluation_forced_indices': forced,
              'evaluation_additional_merges': training['component_count'] - full['component_count']}
    if stored is not None:
        for key, value in result.items():
            if key not in ('training', 'full'):
                assert stored[key] == value, (subset, key)
        verify_forest(stored['training'], training, train)
        verify_forest(stored['full'], full, edges)
    return result


def invariant_signature(results):
    output = []
    for item in results:
        value = {key: item[key] for key in ('subset', 'training_edge_count', 'evaluation_edge_count',
                                          'evaluation_pairs_already_forced', 'evaluation_additional_merges',
                                          'evaluation_forced_indices')}
        for split in ('training', 'full'):
            info = item[split]
            flat = sum((info['class_streams'][name] for name in NAMES), [])
            first_occurrence = list(dict.fromkeys(flat))
            lookup = {label: i for i, label in enumerate(first_occurrence)}
            normalized = [[lookup[label] for label in info['class_streams'][name]] for name in NAMES]
            value[split] = [info['component_sizes_descending'], normalized,
                            info['forced_adjacent_equal_pairs']]
        output.append(value)
    return digest(output)


def main():
    path = ROOT / 'results/alignment_static.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-alignment-static-closure-v1' and report['key'] is None
    assert report['seed'] == SEED and report['joint_hypothesis_subset'] == 7
    assert report['windows'] == [list(row) for row in WINDOWS]
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert set(sum((corpus[name] for name in NAMES), [])) == set(range(83))
    assert report['lengths'] == dict(zip(NAMES, LENGTHS))
    check_capabilities(report['capability_checks'])
    assert len(report['subsets']) == 8
    results = [analyze(corpus, subset, report['subsets'][subset]) for subset in range(8)]
    signature = invariant_signature(results)
    assert signature == report['invariant_signature_sha256']
    assert len(report['invariance_controls']) == 16
    for index, stored in enumerate(report['invariance_controls']):
        seed = SEED + 400 + index
        permutation = random.Random(seed).sample(range(83), 83)
        renamed = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        assert stored['seed'] == seed and digest(permutation) == stored['permutation_sha256']
        assert digest(renamed) == stored['raw_sha256']
        actual = invariant_signature([analyze(renamed, subset) for subset in range(8)])
        assert actual == signature == stored['invariant_sha256']
    # Descriptive consequences of frozen class streams, added after target
    # evaluation. No fitting, new threshold, model change or significance claim.
    joint = results[7]['full']
    masses = {group[0]: sum(value in group for name in NAMES for value in corpus[name])
              for group in joint['components']}
    assert sum(masses.values()) == 1036
    longest = None
    for name in NAMES:
        row = joint['class_streams'][name]
        begin = 0
        while begin < len(row):
            end = begin + 1
            while end < len(row) and row[end] == row[begin]:
                end += 1
            candidate = {'panel': name, 'start': begin, 'end': end,
                         'class_representative': row[begin], 'length': end - begin}
            if longest is None or candidate['length'] > longest['length']:
                longest = candidate
            begin = end
    group = next(group for group in joint['components'] if group[0] == longest['class_representative'])
    assert all(x in group for x in corpus[longest['panel']][longest['start']:longest['end']])
    consequences = {'derivation_status': 'post-evaluation description of frozen class streams; no refit or criterion change',
                    'class_cell_counts': masses, 'largest_class_cell_count': max(masses.values()),
                    'plaintext_character_count_upper_bound': joint['component_count'],
                    'longest_forced_constant_run': longest,
                    'forced_adjacent_equal_pairs': sum(joint['forced_adjacent_equal_pairs'].values())}
    audit = {'schema': 'eyes-alignment-static-independent-audit-v1',
             'report_sha256': file_hash(path), 'checker_sha256': file_hash(Path(__file__)),
             'tiny_exhaustive': 64, 'dense_partition_recovery_and_negatives': 16,
             'subsets_checked': 8, 'global_renaming_controls': 16,
             'source_forests_and_frozen_closure_verified': True,
             'joint_consequences': consequences,
             'key': None, 'scope': 'Conditional equality implications, not a plaintext solution or significance test.'}
    output = ROOT / 'results/alignment_static_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent bitset closure, source-grounded forests, all8subsets/splits,64tiny+16dense gates,16invariant controls')
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
