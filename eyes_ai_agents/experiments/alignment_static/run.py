"""N19: exact equality closure under explicitly hypothetical plaintext repeats."""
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
CORPUS_HASH = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def partition(size, pairs):
    parents = list(range(size))

    def find(value):
        while parents[value] != value:
            parents[value] = parents[parents[value]]
            value = parents[value]
        return value

    forest = []
    for index, (first, second) in enumerate(pairs):
        left, right = find(first), find(second)
        if left != right:
            parents[max(left, right)] = min(left, right)
            forest.append(index)
    groups = {}
    for value in range(size):
        groups.setdefault(find(value), []).append(value)
    components = sorted(groups.values())
    labels = [None] * size
    for group in components:
        for value in group:
            labels[value] = group[0]
    return components, labels, forest


def capabilities():
    rng = random.Random(SEED)
    tiny = []
    for _ in range(64):
        pairs = [(rng.randrange(4), rng.randrange(4)) for _ in range(rng.randrange(13))]
        components, labels, _ = partition(4, pairs)
        accepted = []
        for mapping in itertools.product(range(2), repeat=4):
            valid = all(mapping[a] == mapping[b] for a, b in pairs)
            factors = all(mapping[a] == mapping[b] for a in range(4) for b in range(4) if labels[a] == labels[b])
            assert valid == factors
            if valid:
                accepted.append(list(mapping))
        assert len(accepted) == 2 ** len(components)
        tiny.append({'pairs': pairs, 'components': components, 'valid_maps': len(accepted),
                     'accepted_sha256': digest(accepted)})
    dense = []
    for _ in range(16):
        count = rng.randint(2, 28)
        values = rng.sample(range(83), 83)
        groups = [sorted(values[i::count]) for i in range(count)]
        pairs = [(a, b) for group in groups for a, b in zip(group, group[1:])]
        rng.shuffle(pairs)
        components, _, _ = partition(83, pairs)
        assert components == sorted(groups)
        negative = (groups[0][0], groups[1][0])
        bad_components, _, _ = partition(83, pairs + [negative])
        expected = sorted([sorted(groups[0] + groups[1])] + groups[2:])
        assert bad_components == expected
        dense.append({'group_count': count, 'groups_sha256': digest(sorted(groups)),
                      'pairs_sha256': digest(pairs), 'injected_negative': negative,
                      'merged_sha256': digest(bad_components)})
    return {'tiny_exhaustive': tiny, 'dense_recovery_and_negative': dense, 'passed': True}


def edges_for(corpus, subset):
    records = []
    for relation, (first, start, second, other, length) in enumerate(WINDOWS):
        if not subset & (1 << relation):
            continue
        for offset in range(length):
            a, b = start + offset, other + offset
            train = a < 2 * len(corpus[first]) // 3 and b < 2 * len(corpus[second]) // 3
            records.append({'relation': relation, 'offset': offset,
                            'source': [first, a], 'target': [second, b],
                            'labels': [corpus[first][a], corpus[second][b]],
                            'split': 'training' if train else 'evaluation'})
    return records


def describe(corpus, records):
    components, labels, forest = partition(83, [row['labels'] for row in records])
    streams = {name: [labels[x] for x in corpus[name]] for name in NAMES}
    # IDs below are observed-class IDs, not recovered characters.
    return {'components': components, 'component_count': len(components),
            'component_sizes_descending': sorted(map(len, components), reverse=True),
            'character_count_upper_bound': len(components),
            'number_of_maps_to_K_characters': f'K^{len(components)}',
            'class_streams': streams,
            'forced_adjacent_equal_pairs': {name: sum(a == b for a, b in zip(row, row[1:]))
                                            for name, row in streams.items()},
            'spanning_forest': [records[index] for index in forest]}


def analyze(corpus, subset):
    records = edges_for(corpus, subset)
    train = [row for row in records if row['split'] == 'training']
    evaluation = [row for row in records if row['split'] == 'evaluation']
    # Evaluate with training closure frozen; never add suffix edges here.
    training = describe(corpus, train)
    classes = {value: group[0] for group in training['components'] for value in group}
    forced = [index for index, row in enumerate(evaluation) if classes[row['labels'][0]] == classes[row['labels'][1]]]
    full = describe(corpus, records)
    return {'subset': subset, 'hypotheses': [i for i in range(3) if subset & (1 << i)],
            'edge_records': records, 'training_edge_count': len(train),
            'evaluation_edge_count': len(evaluation), 'training': training,
            'evaluation_pairs_already_forced': len(forced), 'evaluation_forced_indices': forced,
            'evaluation_additional_merges': training['component_count'] - full['component_count'],
            'full': full}


def invariant_signature(result):
    output = []
    for item in result:
        value = {key: item[key] for key in ('subset', 'training_edge_count', 'evaluation_edge_count',
                                          'evaluation_pairs_already_forced', 'evaluation_additional_merges',
                                          'evaluation_forced_indices')}
        for split in ('training', 'full'):
            info = item[split]
            seen = {}
            normalized = []
            for name in NAMES:
                row = []
                for label in info['class_streams'][name]:
                    if label not in seen:
                        seen[label] = len(seen)
                    row.append(seen[label])
                normalized.append(row)
            value[split] = [info['component_sizes_descending'], normalized,
                            info['forced_adjacent_equal_pairs']]
        output.append(value)
    return digest(output)


def main():
    gates = capabilities()
    path = ROOT / 'data/corpus.json'
    assert file_hash(path) == CORPUS_HASH
    data = json.loads(path.read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert set(sum((corpus[name] for name in NAMES), [])) == set(range(83))
    results = [analyze(corpus, subset) for subset in range(8)]
    signature = invariant_signature(results)
    controls = []
    for index in range(16):
        permutation = random.Random(SEED + 400 + index).sample(range(83), 83)
        renamed = {name: [permutation[x] for x in corpus[name]] for name in NAMES}
        changed_signature = invariant_signature([analyze(renamed, subset) for subset in range(8)])
        assert changed_signature == signature
        controls.append({'seed': SEED + 400 + index, 'permutation_sha256': digest(permutation),
                         'raw_sha256': digest(renamed), 'invariant_sha256': changed_signature})
    report = {'schema': 'eyes-alignment-static-closure-v1', 'seed': SEED, 'key': None,
              'coordinates': 'zero-based,header-inclusive,half-open', 'lengths': dict(zip(NAMES, LENGTHS)),
              'windows': WINDOWS, 'joint_hypothesis_subset': 7,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in
                         (path, HERE / 'PROTOCOL.md', Path(__file__))},
              'capability_checks': gates, 'subsets': results, 'invariance_controls': controls,
              'invariant_signature_sha256': signature,
              'limitations': ['Repeated plaintext in these windows is a hypothesis, not a ciphertext observation.',
                              'Class IDs are not letters; different classes may still decode alike.',
                              'Global renaming controls are invariant by theorem; no significance or discovery claim.',
                              'Retrospective exposed data; no language/key fitting or meaningfulness threshold.',
                              'This conditional audit does not identify or exclude a complete historical cipher.']}
    output = ROOT / 'results/alignment_static.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    for item in results:
        info = item['full']
        print('subset', item['subset'], 'components', info['component_count'],
              'sizes', info['component_sizes_descending'],
              'forced adjacent pairs', sum(info['forced_adjacent_equal_pairs'].values()), flush=True)
    print('Report SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
