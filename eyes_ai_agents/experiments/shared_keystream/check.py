"""Independent co-column witnesses, full cyclic-window oracles and wheel replay."""
import hashlib
import itertools
import json
import random
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102729


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prefixes(raw):
    return {n: row[:len(row) * 2 // 3] for n, row in raw.items()}


def adjacency(raw, n):
    columns = [set(row[i] for row in raw.values() if i < len(row)) for i in range(max(map(len, raw.values())))]
    result = []
    for c in range(n):
        related = set()
        for column in columns:
            if c in column:
                related.update(column - {c})
        result.append(sorted(related))
    return result


def audit_analysis(stored, raw, n, cap):
    neighbors = adjacency(raw, n)
    degrees = list(map(len, neighbors))
    assert stored['n'] == n and stored['cap'] == cap and stored['prefix_sha256'] == digest(raw)
    assert stored['graph_sha256'] == digest(neighbors) and stored['degrees'] == degrees
    assert stored['max_degree'] == max(degrees)
    assert stored['necessary_window_size_lower_bound'] == (max(degrees) + 1) // 2 + 1
    violations = [c for c in range(n) if degrees[c] > 2 * (cap - 1)]
    if not violations:
        assert stored['status'] == 'UNKNOWN_SURVIVES_DEGREE_BOUND' and 'certificate' not in stored
        return
    assert stored['status'] == 'EXCLUDED_BOUNDED_FAMILY'
    certificate = stored['certificate']
    c = certificate['center']
    assert c == min(violations)
    selected = neighbors[c][:2 * (cap - 1) + 1]
    assert certificate['neighbors'] == selected and len(certificate['edges']) == len(selected)
    assert len(set(selected)) == len(selected) > 2 * (cap - 1) and c not in selected
    for other, edge in zip(selected, certificate['edges']):
        assert edge['neighbor'] == other
        a, b = edge['panels']
        i = edge['position']
        assert a < b and i < len(raw[a]) and i < len(raw[b])
        assert {raw[a][i], raw[b][i]} == {c, other}
        candidates = [(x, y, j) for x in sorted(raw) for y in sorted(raw) if x < y
                      for j in range(min(len(raw[x]), len(raw[y]))) if {raw[x][j], raw[y][j]} == {c, other}]
        assert (a, b, i) == min(candidates)


def complete_oracle(raw, n, cap):
    columns = [set(row[i] for row in raw.values() if i < len(row)) for i in range(max(map(len, raw.values())))]
    for order in itertools.permutations(range(n)):
        doubled = order + order
        windows = [set(doubled[i:i + cap]) for i in range(n)]
        if all(any(column <= window for window in windows) for column in columns):
            return True
    return False


def verify_witness(witness, raw, n, cap):
    q, keys = witness['q'], witness['keystream']
    assert sorted(q) == list(range(n)) and len(keys) == max(map(len, raw.values()))
    order = sorted(range(n), key=q.__getitem__)
    for row in raw.values():
        for i, c in enumerate(row):
            wheel = deque(order)
            wheel.rotate(keys[i])
            assert 0 <= keys[i] < n and wheel.index(c) < cap


def audit_gates(gates):
    assert len(gates['tiny']) == 64 and len(gates['boundary']) == len(gates['full']) == 32
    compatible_count = undetected_impossible = 0
    for i, record in enumerate(gates['tiny']):
        rng = random.Random(SEED + i)
        cap = i % 2 + 1
        if i == 0:
            cap, raw = 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
        elif i < 32:
            raw = {n: [rng.randrange(5) for _ in range(7)] for n in ('A', 'B')}
        else:
            q, keys = rng.sample(range(5), 5), [rng.randrange(5) for _ in range(7)]
            order = sorted(range(5), key=q.__getitem__)
            raw = {}
            for n in ('A', 'B'):
                row = []
                for k in keys:
                    wheel = deque(order)
                    wheel.rotate(k)
                    row.append(wheel[rng.randrange(cap)])
                raw[n] = row
        assert record['cap'] == cap and record['raw'] == raw
        compatible = complete_oracle(raw, 5, cap)
        assert compatible == (record['oracle_witness'] is not None)
        if compatible:
            verify_witness(record['oracle_witness'], raw, 5, cap)
            compatible_count += 1
        audit_analysis(record['analysis'], raw, 5, cap)
        if record['analysis']['status'] == 'EXCLUDED_BOUNDED_FAMILY':
            assert not compatible
        elif not compatible:
            undetected_impossible += 1
        if i >= 32:
            assert compatible
        if i == 0:
            assert not compatible and record['analysis']['status'] == 'UNKNOWN_SURVIVES_DEGREE_BOUND'
    for i, record in enumerate(gates['boundary']):
        permutation = random.Random(SEED + 100 + i).sample(range(7), 7)
        positive = {'A': [permutation[0]] * 4, 'B': [permutation[x] for x in (1, 2, 5, 6)]}
        negative = {'A': positive['A'] + [permutation[0]], 'B': positive['B'] + [permutation[3]]}
        assert complete_oracle(positive, 7, 3) and not complete_oracle(negative, 7, 3)
        verify_witness(record['positive_oracle'], positive, 7, 3)
        audit_analysis(record['positive'], positive, 7, 3)
        audit_analysis(record['negative'], negative, 7, 3)
        assert record['positive']['max_degree'] == 4 and record['positive']['status'] == 'UNKNOWN_SURVIVES_DEGREE_BOUND'
        assert record['negative']['max_degree'] == 5 and record['negative']['status'] == 'EXCLUDED_BOUNDED_FAMILY'
    for i, record in enumerate(gates['full']):
        rng = random.Random(SEED + 200 + i)
        cap = 26 if i < 16 else 30
        q = rng.sample(range(83), 83)
        keys = [rng.randrange(83)]
        for _ in range(max(LENGTHS) - 1):
            keys.append((keys[-1] + rng.randrange(cap, 84 - cap)) % 83)
        plain = {n: [rng.randrange(cap) for _ in range(length)] for n, length in zip(NAMES, LENGTHS)}
        order = sorted(range(83), key=q.__getitem__)
        wheels = []
        for k in keys:
            wheel = deque(order)
            wheel.rotate(k)
            wheels.append(wheel)
        raw = {n: [wheels[j][p] for j, p in enumerate(row)] for n, row in plain.items()}
        assert record['q'] == q and record['keystream'] == keys and record['cap'] == cap
        assert digest({'q': q, 'keystream': keys}) == record['key_sha256']
        assert record['plain_sha256'] == digest(plain) and record['raw_sha256'] == digest(raw)
        assert all([wheels[j].index(c) for j, c in enumerate(row)] == plain[n] for n, row in raw.items())
        assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
        assert record['raw_label_coverage'] == len(set(sum(raw.values(), [])))
        audit_analysis(record['analysis'], prefixes(raw), 83, cap)
        assert record['analysis']['status'] == 'UNKNOWN_SURVIVES_DEGREE_BOUND'
    return {'tiny_oracles': 64, 'tiny_compatible': compatible_count,
            'tiny_impossible_but_unknown_under_degree_bound': undetected_impossible,
            'boundary_pairs': 32, 'full_size_positive_plants': 32}


def main():
    path = ROOT / 'results/shared_keystream.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-shared-keystream-bound-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_symbols'] == 688
    assert report['reserved_suffix_symbols'] == 348 and report['key_fits'] == report['plaintext_fits'] == 0
    assert report['run_status'] == 'finished;independent audit pending'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    raw = data['full']
    assert tuple(len(raw[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    audit = {'schema': 'eyes-shared-keystream-independent-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)), 'gates': audit_gates(report['gates']),
             'target_status': report['target']['status'], 'max_degree': report['target']['max_degree'],
             'necessary_window_size_lower_bound': report['target']['necessary_window_size_lower_bound'],
             'controls': 16, 'scope': 'Only shared83q/synchronousK/contiguousL<=30;not general cipher exclusion or solution.'}
    audit_analysis(report['target'], prefixes(raw), 83, 30)
    assert len(report['controls']) == 16
    for i, control in enumerate(report['controls']):
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        changed = {n: [permutation[x] for x in row] for n, row in raw.items()}
        assert control['index'] == i and control['permutation_sha256'] == digest(permutation)
        assert control['raw_sha256'] == digest(changed)
        audit_analysis(control['analysis'], prefixes(changed), 83, 30)
        assert control['analysis']['status'] == report['target']['status']
        assert sorted(control['analysis']['degrees']) == sorted(report['target']['degrees'])
    output = ROOT / 'results/shared_keystream_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
