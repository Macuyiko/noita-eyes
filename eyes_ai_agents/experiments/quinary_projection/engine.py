"""N73 exact fixed projection and registered-window diagnostics, not decoding."""
import hashlib
import json
import random


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N73|2026103073|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def pattern(row):
    seen, out = {}, []
    for value in row:
        if value not in seen:
            seen[value] = len(seen)
        out.append(seen[value])
    return out


def assess(left, right):
    assert len(left) == len(right)
    a, b = pattern(left), pattern(right)
    conflict = None
    if a != b:
        for i in range(len(left)):
            for j in range(i + 1, len(left)):
                ae, be = left[i] == left[j], right[i] == right[j]
                if ae != be:
                    conflict = {'offsets': [i, j], 'a': [left[i], left[j]], 'b': [right[i], right[j]],
                                'a_equal': ae, 'b_equal': be}
                    break
            if conflict:
                break
        assert conflict is not None
    return {'isomorphic': a == b, 'a_pattern': a, 'b_pattern': b,
            'map': [list(pair) for pair in sorted(set(zip(left, right)))] if a == b else None, 'conflict': conflict}


def quotient_condition(raw_map, modulus):
    return all((a % modulus == c % modulus) == (b % modulus == d % modulus)
               for a, b in raw_map for c, d in raw_map)


def window(raw, coordinates):
    name_a, start_a, name_b, start_b, length = coordinates
    assert 0 <= start_a < start_a + length <= len(raw[name_a]) and 0 <= start_b < start_b + length <= len(raw[name_b])
    left, right = raw[name_a][start_a:start_a + length], raw[name_b][start_b:start_b + length]
    raw_test = assess(left, right)
    payload_test = assess([x % 25 for x in left], [x % 25 for x in right])
    factor = quotient_condition(raw_test['map'], 25) if raw_test['isomorphic'] else None
    if factor is not None:
        assert factor == payload_test['isomorphic']
    cells = None
    if payload_test['conflict']:
        i, j = payload_test['conflict']['offsets']
        cells = {'a': [[name_a, start_a + i], [name_a, start_a + j]],
                 'b': [[name_b, start_b + i], [name_b, start_b + j]],
                 'raw_a': [left[i], left[j]], 'raw_b': [right[i], right[j]]}
    return {'window': list(coordinates), 'raw_values': [left, right], 'raw': raw_test, 'payload': payload_test,
            'quotient_fiber_condition': factor, 'payload_conflict_cells': cells}


def analyze(raw, windows):
    joint = [[0] * 25 for _ in range(4)]
    raw_counts = [0] * 83
    tag, payload, adjacency = {}, {}, {}
    for name, row in raw.items():
        assert row and all(type(x) is int and 0 <= x < 83 for x in row)
        tag[name], payload[name] = [], []
        for x in row:
            t, p = x // 25, x % 25
            assert 25 * t + p == x
            joint[t][p] += 1
            raw_counts[x] += 1
            tag[name].append(t)
            payload[name].append(p)
        adjacency[name] = {'raw_equal': sum(a == b for a, b in zip(row, row[1:])),
                           'payload_equal': sum(a == b for a, b in zip(payload[name], payload[name][1:]))}
    tests = [window(raw, coordinates) for coordinates in windows]
    primary = [['E2', 39, 'E2', 74, 32], ['E4', 57, 'E5', 58, 33], ['E4', 68, 'W4', 71, 34]]
    primary_indices = [windows.index(item) for item in primary] if all(item in windows for item in primary) else []
    return {'raw_sha256': digest(raw), 'tag_sha256': digest(tag), 'payload_sha256': digest(payload),
            'cells': sum(map(len, raw.values())), 'raw_counts': raw_counts, 'joint_counts': joint,
            'raw_support': [x for x, count in enumerate(raw_counts) if count],
            'tag_counts': [sum(row) for row in joint], 'payload_counts': [sum(joint[t][p] for t in range(4)) for p in range(25)],
            'payload_support': sorted({p for row in payload.values() for p in row}),
            'tag3_payload_support': [p for p in range(25) if joint[3][p]],
            'adjacency': adjacency, 'total_raw_equal': sum(x['raw_equal'] for x in adjacency.values()),
            'total_payload_equal': sum(x['payload_equal'] for x in adjacency.values()), 'windows': tests,
            'primary_indices': primary_indices, 'preserved_windows': sum(test['payload']['isomorphic'] for test in tests),
            'preserved_primary_windows': sum(tests[i]['payload']['isomorphic'] for i in primary_indices)}


def positive(i):
    rng = random.Random(seed('positive', i))
    targets = rng.sample(range(8), 8) + rng.sample(range(8, 25), 17)
    permutation = [None] * 83
    for residue in range(25):
        source = [x for x in range(83) if x % 25 == residue]
        images = [x for x in range(83) if x % 25 == targets[residue]]
        for x, y in zip(source, rng.sample(images, len(images))):
            permutation[x] = y
    source = rng.sample(range(83), 83) + [rng.randrange(83) for _ in range(953)]
    return {'index': i, 'permutation': permutation, 'payload_permutation': targets,
            'source': source, 'counterpart': [permutation[x] for x in source]}
