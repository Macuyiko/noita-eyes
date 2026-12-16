"""N73 independent literal pair/fiber/source audit, no producer imports."""
import copy
import gzip
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SCOPE = {'projection': 'tag=x//25,payload=x%25', 'cells': 1036, 'coordinates': 'zero-based, header-inclusive, half-open',
         'control_count': 1024, 'window_count': 12, 'plaintext_established': False, 'key_established': False,
         'mechanism_established': False, 'percentage75_replicated': False, 'HTTP_requests': 0, 'language_fits': 0}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N73|2026103073|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def direct_pattern(row):
    first_positions = sorted({row.index(value) for value in row})
    return [first_positions.index(row.index(value)) for value in row]


def literal_assess(left, right):
    assert len(left) == len(right)
    first = next(((i, j) for i in range(len(left)) for j in range(i + 1, len(left))
                  if (left[i] == left[j]) != (right[i] == right[j])), None)
    conflict = None
    if first:
        i, j = first
        conflict = {'offsets': [i, j], 'a': [left[i], left[j]], 'b': [right[i], right[j]],
                    'a_equal': left[i] == left[j], 'b_equal': right[i] == right[j]}
    mapping = None
    if first is None:
        mapping = sorted({(x, y) for x, y in zip(left, right)})
        assert len(mapping) == len({x for x, _ in mapping}) == len({y for _, y in mapping})
    return {'isomorphic': first is None, 'a_pattern': direct_pattern(left), 'b_pattern': direct_pattern(right),
            'map': list(map(list, mapping)) if mapping is not None else None, 'conflict': conflict}


def validate_assessment(left, right, record):
    assert record == literal_assess(left, right)
    if record['isomorphic']:
        mapping = dict(record['map'])
        assert all(mapping[a] == b for a, b in zip(left, right))


def literal_window(raw, coordinates):
    a, x, b, y, length = coordinates
    assert 0 <= x < x + length <= len(raw[a]) and 0 <= y < y + length <= len(raw[b])
    left, right = list(raw[a][x:x + length]), list(raw[b][y:y + length])
    original = literal_assess(left, right)
    projected = literal_assess([value % 25 for value in left], [value % 25 for value in right])
    condition = None
    if original['isomorphic']:
        buckets = {}
        for source, image in original['map']:
            buckets.setdefault(source % 25, set()).add(image % 25)
        condition = all(len(images) == 1 for images in buckets.values())
        if condition:
            condition = len({next(iter(images)) for images in buckets.values()}) == len(buckets)
        assert condition == projected['isomorphic']
    cells = None
    if projected['conflict']:
        i, j = projected['conflict']['offsets']
        cells = {'a': [[a, x + i], [a, x + j]], 'b': [[b, y + i], [b, y + j]],
                 'raw_a': [left[i], left[j]], 'raw_b': [right[i], right[j]]}
    return {'window': list(coordinates), 'raw_values': [left, right], 'raw': original, 'payload': projected,
            'quotient_fiber_condition': condition, 'payload_conflict_cells': cells}


def literal_analysis(raw, windows):
    values = [value for row in raw.values() for value in row]
    assert all(type(value) is int and 0 <= value <= 82 for value in values)
    counts = Counter(values)
    tags = {name: [value // 25 for value in row] for name, row in raw.items()}
    payload = {name: [value - 25 * tag for value, tag in zip(row, tags[name])] for name, row in raw.items()}
    assert all(25 * tags[name][i] + payload[name][i] == value for name, row in raw.items() for i, value in enumerate(row))
    joint = [[sum(1 for value in values if divmod(value, 25) == (t, p)) for p in range(25)] for t in range(4)]
    adjacency = {name: {'raw_equal': sum(row[i - 1] == row[i] for i in range(1, len(row))),
                        'payload_equal': sum(payload[name][i - 1] == payload[name][i] for i in range(1, len(row)))}
                 for name, row in raw.items()}
    tests = [literal_window(raw, coordinates) for coordinates in windows]
    primary = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33), ('E4', 68, 'W4', 71, 34)]
    primary_indices = [list(map(tuple, windows)).index(item) for item in primary] if all(item in list(map(tuple, windows)) for item in primary) else []
    return {'raw_sha256': digest(raw), 'tag_sha256': digest(tags), 'payload_sha256': digest(payload), 'cells': len(values),
            'raw_counts': [counts[x] for x in range(83)], 'joint_counts': joint, 'raw_support': sorted(counts),
            'tag_counts': [sum(value // 25 == t for value in values) for t in range(4)],
            'payload_counts': [sum(value % 25 == p for value in values) for p in range(25)],
            'payload_support': sorted({value % 25 for value in values}),
            'tag3_payload_support': sorted({value % 25 for value in values if value // 25 == 3}),
            'adjacency': adjacency, 'total_raw_equal': sum(item['raw_equal'] for item in adjacency.values()),
            'total_payload_equal': sum(item['payload_equal'] for item in adjacency.values()), 'windows': tests,
            'primary_indices': primary_indices, 'preserved_windows': sum(test['payload']['isomorphic'] for test in tests),
            'preserved_primary_windows': sum(tests[i]['payload']['isomorphic'] for i in primary_indices)}


def validate_analysis(raw, windows, record):
    assert record == literal_analysis(raw, windows)


def validate_rename(original, permutation, changed):
    assert sorted(permutation) == list(range(83)) and list(original) == list(changed)
    for name, row in original.items():
        assert changed[name] == [permutation[value] for value in row]
    assert sorted(Counter(value for row in original.values() for value in row).values()) == sorted(Counter(value for row in changed.values() for value in row).values())


def positive(i):
    rng = random.Random(seed('positive', i))
    images = rng.sample(list(range(8)), 8) + rng.sample(list(range(8, 25)), 17)
    f = [None] * 83
    for payload in range(25):
        source = list(range(payload, 83, 25))
        destination = rng.sample(list(range(images[payload], 83, 25)), len(source))
        for x, y in zip(source, destination):
            f[x] = y
    row = rng.sample(list(range(83)), 83)
    row.extend(rng.randrange(83) for _ in range(953))
    return {'index': i, 'permutation': f, 'payload_permutation': images, 'source': row, 'counterpart': [f[x] for x in row]}


def validate_positive(record):
    assert record == positive(record['index'])
    f, g = record['permutation'], record['payload_permutation']
    assert sorted(f) == list(range(83)) and sorted(g) == list(range(25))
    assert len(record['source']) == len(record['counterpart']) == 1036
    assert all(f[x] % 25 == g[x % 25] for x in range(83))
    # Pairwise scans suffice to audit compatibility; no discovery or language fit.
    assert literal_assess(record['source'], record['counterpart'])['map'] == [[x, f[x]] for x in range(83)]
    assert literal_assess([x % 25 for x in record['source']], [x % 25 for x in record['counterpart']])['map'] == [[x, g[x]] for x in range(25)]


def audit_tiny(records):
    offset, preserved = 0, 0
    for source in itertools.product(range(5), repeat=3):
        for f in itertools.permutations(range(5)):
            r = records[offset]
            left, right = list(source), [f[x] for x in source]
            assert r['source'] == left and r['permutation'] == list(f)
            validate_assessment(left, right, r['raw'])
            validate_assessment([x % 2 for x in left], [x % 2 for x in right], r['projected'])
            buckets = {}
            for x in set(left):
                buckets.setdefault(x % 2, set()).add(f[x] % 2)
            condition = all(len(images) == 1 for images in buckets.values())
            if condition:
                condition = len({next(iter(images)) for images in buckets.values()}) == len(buckets)
            assert condition == r['fiber_condition'] == r['projected']['isomorphic'] and r['raw']['isomorphic']
            preserved += condition
            offset += 1
    assert offset == len(records) == 15000
    return {'cases': offset, 'preserved': preserved, 'destroyed': offset - preserved}


def scope_guard(scope):
    assert scope == SCOPE


def negatives():
    output = []
    def reject(name, call):
        try:
            call()
        except AssertionError:
            output.append(name)
            return
        raise AssertionError(name + ' accepted')
    raw = {'A': [0, 25, 82]}
    bad = literal_analysis(raw, [])
    bad['payload_counts'][0] += 1
    reject('wrong_projection_support', lambda: validate_analysis(raw, [], bad))
    factor = literal_assess([0, 1, 0], [1, 0, 1])
    factor['map'] = [[0, 1], [1, 1]]
    reject('invalid_factor_map', lambda: validate_assessment([0, 1, 0], [1, 0, 1], factor))
    counter = literal_assess([0, 0, 0], [0, 1, 0])
    counter['isomorphic'], counter['conflict'] = True, None
    reject('false_preservation_certificate', lambda: validate_assessment([0, 0, 0], [0, 1, 0], counter))
    raw = {'A': [0, 25, 0], 'B': [0, 1, 0]}
    coordinates = ['A', 0, 'B', 0, 3]
    changed = literal_analysis(raw, [coordinates])
    changed['windows'][0]['payload_conflict_cells']['a'][0][1] = 1
    reject('bad_source_coordinate', lambda: validate_analysis(raw, [coordinates], changed))
    original = {'A': [0, 1], 'B': [1, 0]}
    not_global = {'A': [0, 1], 'B': [2, 0]}
    reject('not_one_global_rename', lambda: validate_rename(original, list(range(83)), not_global))
    reject('class_ID_as_plaintext', lambda: scope_guard(SCOPE | {'plaintext_established': True}))
    return output


def main():
    result_path = ROOT / 'results/quinary_projection.json'
    result = json.loads(result_path.read_text())
    assert result['status'] == 'FINISHED_FIXED_QUINARY_PROJECTION_AUDIT_PENDING'
    scope_guard(result['scope'])
    for name, h in result['hashes'].items():
        assert sha(ROOT / name) == h
    pre = json.loads((ROOT / 'results/quinary_projection_preflight.json').read_text())
    for name, h in pre['hashes'].items():
        assert sha(ROOT / name) == h
    assert sha(ROOT / pre['tiny_artifact']) == pre['tiny_sha256']
    tiny = json.loads(gzip.decompress((ROOT / pre['tiny_artifact']).read_bytes()))
    assert pre['tiny_summary'] == audit_tiny(tiny)
    assert pre['negative_fixtures'] == negatives() and len(pre['positives']) == 16
    for record in pre['positives']:
        validate_positive(record)
    counterexample = pre['explicit_counterexample']
    validate_assessment([0, 25, 0], [0, 1, 0], counterexample['raw'])
    validate_assessment([0, 0, 0], [0, 1, 0], counterexample['payload'])
    assert counterexample['raw']['isomorphic'] and not counterexample['payload']['isomorphic']
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert list(corpus) == list(NAMES) and tuple(map(len, corpus.values())) == LENGTHS
    windows = json.loads((ROOT / 'data/relations.json').read_text())['windows']
    assert len(windows) == 12
    actual = result['actual']
    validate_analysis(corpus, windows, actual)
    assert actual['cells'] == 1036 and actual['raw_support'] == list(range(83))
    assert actual['payload_support'] == list(range(25)) and actual['tag3_payload_support'] == list(range(8))
    assert all(window['raw']['isomorphic'] for window in actual['windows'])
    assert sha(ROOT / result['controls_artifact']) == result['controls_sha256']
    controls = json.loads(gzip.decompress((ROOT / result['controls_artifact']).read_bytes()))
    assert len(controls) == 1024
    distribution, primary_distribution, adjacency_distribution = Counter(), Counter(), Counter()
    for i, record in enumerate(controls):
        f = random.Random(seed('rename', i)).sample(list(range(83)), 83)
        assert record['index'] == i and record['permutation'] == f
        changed = {name: [f[value] for value in row] for name, row in corpus.items()}
        validate_rename(corpus, f, changed)
        validate_analysis(changed, windows, record['analysis'])
        assert all(window['raw']['isomorphic'] for window in record['analysis']['windows'])
        distribution[record['analysis']['preserved_windows']] += 1
        primary_distribution[record['analysis']['preserved_primary_windows']] += 1
        adjacency_distribution[record['analysis']['total_payload_equal']] += 1
    expected = {'preserved_windows': {str(k): v for k, v in sorted(distribution.items())},
                'preserved_primary_windows': {str(k): v for k, v in sorted(primary_distribution.items())},
                'adjacent_payload_equal': {str(k): v for k, v in sorted(adjacency_distribution.items())}}
    assert result['control_summary'] == expected and result['dataset_window_checks'] == 12300
    output = ROOT / 'results/quinary_projection_audit.json'
    assert not output.exists()
    output.write_text(json.dumps({'status': 'PASS_EXACT_PROJECTION_QUOTIENT_SOURCE_AND_ALL_CONTROLS_AUDIT_NOT_PLAINTEXT',
                                 'result_sha256': sha(result_path), 'checker_sha256': sha(__file__), 'tiny_summary': pre['tiny_summary'],
                                 'full_positive_pairs': 16, 'control_count': 1024, 'registered_window_checks': 12300,
                                 'actual_preserved_windows': actual['preserved_windows'],
                                 'actual_preserved_primary_windows': actual['preserved_primary_windows'],
                                 'actual_adjacent_payload_equal': actual['total_payload_equal'],
                                 'control_summary': expected, 'negative_fixtures': negatives(),
                                 'scope': 'Fixed mod25 projection/quotient condition and original motif-preserving controls, no75percent metric replication, language/key/meaning or statecipher exclusion.'}, indent=2) + '\n')
    print('PASS N73 independent audit', sha(output), flush=True)


if __name__ == '__main__':
    main()
