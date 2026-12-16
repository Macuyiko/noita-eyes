"""Exact co-column degree certificates; no cipher/key/language fitting."""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus

SEED = 2026102729
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prefix(raw):
    return {n: row[:len(row) * 2 // 3] for n, row in raw.items()}


def graph(raw, n):
    neighbors, witnesses = [set() for _ in range(n)], {}
    for a, b in itertools.combinations(sorted(raw), 2):
        for i, (x, y) in enumerate(zip(raw[a], raw[b])):
            if x == y:
                continue
            neighbors[x].add(y)
            neighbors[y].add(x)
            edge = tuple(sorted((x, y)))
            witnesses.setdefault(edge, {'panels': [a, b], 'position': i})
    return [sorted(row) for row in neighbors], witnesses


def assess(raw, n, cap):
    neighbors, witnesses = graph(raw, n)
    degrees = list(map(len, neighbors))
    selected = next((c for c, degree in enumerate(degrees) if degree > 2 * (cap - 1)), None)
    result = {'n': n, 'cap': cap, 'prefix_sha256': digest(raw), 'graph_sha256': digest(neighbors),
              'degrees': degrees, 'max_degree': max(degrees),
              'necessary_window_size_lower_bound': 1 + (max(degrees) + 1) // 2}
    if selected is None:
        return dict(result, status='UNKNOWN_SURVIVES_DEGREE_BOUND')
    chosen = neighbors[selected][:2 * (cap - 1) + 1]
    certificate = {'center': selected, 'neighbors': chosen,
                   'edges': [dict(witnesses[tuple(sorted((selected, other)))], neighbor=other) for other in chosen]}
    return dict(result, status='EXCLUDED_BOUNDED_FAMILY', certificate=certificate)


def oracle(raw, n, cap):
    for q in itertools.permutations(range(n)):
        phases = []
        for i in range(max(map(len, raw.values()))):
            possible = [k for k in range(n) if all((q[row[i]] + k) % n < cap for row in raw.values() if i < len(row))]
            if not possible:
                break
            phases.append(possible[0])
        else:
            return {'q': list(q), 'keystream': phases}
    return None


def tiny(index):
    rng = random.Random(SEED + index)
    cap = index % 2 + 1
    if index == 0:
        return 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
    if index < 32:
        return cap, {n: [rng.randrange(5) for _ in range(7)] for n in ('A', 'B')}
    q, keys = rng.sample(range(5), 5), [rng.randrange(5) for _ in range(7)]
    inverse = [q.index(i) for i in range(5)]
    return cap, {n: [inverse[(rng.randrange(cap) - k) % 5] for k in keys] for n in ('A', 'B')}


def boundary(index):
    p = random.Random(SEED + 100 + index).sample(range(7), 7)
    positive = {'A': [p[0]] * 4, 'B': [p[x] for x in (1, 2, 5, 6)]}
    negative = {'A': positive['A'] + [p[0]], 'B': positive['B'] + [p[3]]}
    return positive, negative


def full(index):
    rng = random.Random(SEED + 200 + index)
    cap = 26 if index < 16 else 30
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83)]
    for _ in range(max(LENGTHS) - 1):
        keys.append((keys[-1] + rng.randrange(cap, 84 - cap)) % 83)
    plain = {n: [rng.randrange(cap) for _ in range(length)] for n, length in zip(NAMES, LENGTHS)}
    inverse = [q.index(i) for i in range(83)]
    raw = {n: [inverse[(p - keys[i]) % 83] for i, p in enumerate(row)] for n, row in plain.items()}
    return cap, q, keys, plain, raw


def gates():
    result = {'tiny': [], 'boundary': [], 'full': []}
    for i in range(64):
        cap, raw = tiny(i)
        witness, analysis = oracle(raw, 5, cap), assess(raw, 5, cap)
        assert analysis['status'] != 'EXCLUDED_BOUNDED_FAMILY' or witness is None
        if i >= 32:
            assert witness is not None
        if i == 0:
            assert witness is None and analysis['status'] == 'UNKNOWN_SURVIVES_DEGREE_BOUND'
        result['tiny'].append({'raw': raw, 'cap': cap, 'oracle_witness': witness, 'analysis': analysis})
    for i in range(32):
        positive, negative = boundary(i)
        a, b = assess(positive, 7, 3), assess(negative, 7, 3)
        positive_oracle, negative_oracle = oracle(positive, 7, 3), oracle(negative, 7, 3)
        assert a['max_degree'] == 4 and a['status'] == 'UNKNOWN_SURVIVES_DEGREE_BOUND' and positive_oracle is not None
        assert b['max_degree'] == 5 and b['status'] == 'EXCLUDED_BOUNDED_FAMILY' and negative_oracle is None
        result['boundary'].append({'positive': a, 'negative': b, 'positive_oracle': positive_oracle})
    for i in range(32):
        cap, q, keys, plain, raw = full(i)
        assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
        decoded = {n: [(q[c] + keys[i]) % 83 for i, c in enumerate(row)] for n, row in raw.items()}
        assert decoded == plain
        analysis = assess(prefix(raw), 83, cap)
        assert analysis['status'] == 'UNKNOWN_SURVIVES_DEGREE_BOUND'
        result['full'].append({'cap': cap, 'q': q, 'keystream': keys,
                               'key_sha256': digest({'q': q, 'keystream': keys}),
                               'plain_sha256': digest(plain), 'raw_sha256': digest(raw),
                               'raw_label_coverage': len(set(sum(raw.values(), []))), 'analysis': analysis})
    return result


def main():
    path = ROOT / 'results/shared_keystream.json'
    assert not path.exists(), 'Preserve original report'
    raw = load_corpus()
    assert tuple(len(raw[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    report = {'schema': 'eyes-shared-keystream-bound-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'training_symbols': 688, 'reserved_suffix_symbols': 348, 'key_fits': 0, 'plaintext_fits': 0,
              'scope': 'Any shared83q/any synchronousK;contiguousL<=30;allfirstsymbols;no panelphase/realignment.',
              'gates': gates(), 'target': assess(prefix(raw), 83, 30), 'controls': [],
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in
                         (ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'check.py',
                          HERE / 'PROTOCOL.md', HERE / 'test_engine.py')}}
    for i in range(16):
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        modified = {n: [permutation[x] for x in row] for n, row in raw.items()}
        analysis = assess(prefix(modified), 83, 30)
        assert analysis['status'] == report['target']['status']
        assert sorted(analysis['degrees']) == sorted(report['target']['degrees'])
        report['controls'].append({'index': i, 'raw_sha256': digest(modified),
                                   'permutation_sha256': digest(permutation), 'analysis': analysis})
    report['run_status'] = 'finished;independent audit pending'
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Target:', report['target']['status'], 'maxdegree=', report['target']['max_degree'],
          'necessary L>=', report['target']['necessary_window_size_lower_bound'])
    if 'certificate' in report['target']:
        print('Certificate center:', report['target']['certificate']['center'])
    print('Report SHA256:', file_hash(path))


if __name__ == '__main__':
    main()
