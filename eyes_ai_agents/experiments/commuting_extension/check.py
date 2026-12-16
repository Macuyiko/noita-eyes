"""N76 independent DFS/minor oracle and literal source-certificate audit."""
import gzip
import hashlib
import json
import math
import random
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = (('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33), ('E4', 68, 'W4', 71, 34))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def rank(rows):
    matrix = [[Fraction(x) for x in row] for row in rows]
    pivot = 0
    for col in range(3):
        hit = next((i for i in range(pivot, len(matrix)) if matrix[i][col]), None)
        if hit is None:
            continue
        matrix[pivot], matrix[hit] = matrix[hit], matrix[pivot]
        divisor = matrix[pivot][col]
        matrix[pivot] = [x / divisor for x in matrix[pivot]]
        for i in range(pivot + 1, len(matrix)):
            factor = matrix[i][col]
            matrix[i] = [x - factor * y for x, y in zip(matrix[i], matrix[pivot])]
        pivot += 1
    return pivot


def determinant(rows, cols):
    m = [[row[c] for c in cols] for row in rows]
    if len(cols) == 1:
        return m[0][0]
    if len(cols) == 2:
        return m[0][0] * m[1][1] - m[0][1] * m[1][0]
    a, b, c = m
    return a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])


def divisor(rows, r):
    if r == 0:
        return 1
    d = 0
    for selected in combinations(rows, r):
        for cols in combinations(range(3), r):
            d = math.gcd(d, determinant(selected, cols))
            if d == 1:
                return 1
    return d


def contains(rows, vector, cached=None):
    r, d = cached if cached is not None else (rank(rows), divisor(rows, rank(rows)))
    if r < 3 and rank(rows + [vector]) != r:
        return False
    if r == 0:
        return True
    for selected in combinations(rows, r - 1):
        for cols in combinations(range(3), r):
            if determinant(list(selected) + [vector], cols) % d:
                return False
    return True


def extract(raw, full):
    result = []
    for j, (a, start, b, other, length) in enumerate(WINDOWS):
        for t in range(length if full else 2 * length // 3):
            result.append({'u': raw[a][start + t], 'v': raw[b][other + t], 'generator': j,
                           'source': [a, start + t, b, other + t]})
    return result


def independent_graph(nodes, edges):
    remaining, results = set(nodes), []
    while remaining:
        root = min(remaining)
        values, stack = {root: (0, 0, 0)}, [root]
        remaining.remove(root)
        while stack:
            u = stack.pop()
            # Reverse edge order / stack DFS, independently of producer BFS.
            for edge in reversed(edges):
                if u == edge['u']:
                    v, sign = edge['v'], 1
                elif u == edge['v']:
                    v, sign = edge['u'], -1
                else:
                    continue
                if v in values:
                    continue
                values[v] = tuple(x + (sign if k == edge['generator'] else 0) for k, x in enumerate(values[u]))
                remaining.remove(v)
                stack.append(v)
        cycles = set()
        for edge in edges:
            if edge['u'] in values:
                cycles.add(tuple(x - y + int(k == edge['generator']) for k, (x, y) in enumerate(zip(values[edge['u']], values[edge['v']]))))
        rows = [list(v) for v in sorted(cycles) if any(v)]
        r = rank(rows)
        d = divisor(rows, r)
        forced = []
        for u, v in combinations(sorted(values), 2):
            delta = [x - y for x, y in zip(values[u], values[v])]
            if contains(rows, delta, (r, d)):
                forced.append([u, v])
        results.append({'vertices': sorted(values), 'rank': r, 'divisor': d, 'forced_pairs': forced})
    return results


def sum_edges(edges, terms):
    boundary, exponents = Counter(), [0, 0, 0]
    assert len({int(i) for i, _ in terms}) == len(terms)
    for i, coefficient in terms:
        assert type(i) is int and 0 <= i < len(edges) and type(coefficient) is int and coefficient
        edge = edges[i]
        boundary[edge['v']] += coefficient
        boundary[edge['u']] -= coefficient
        exponents[edge['generator']] += coefficient
    return {x: n for x, n in boundary.items() if n}, exponents


def certificate_guard(edges, certificate):
    u, v = certificate['pair']
    assert u < v
    boundary, exponents = sum_edges(edges, certificate['edge_coefficients'])
    assert boundary == {u: 1, v: -1} and exponents == [0, 0, 0]


def validate(nodes, edges, result):
    expected = independent_graph(nodes, edges)
    assert result['nodes'] == len(nodes) and result['source_edges'] == len(edges)
    assert len(result['components']) == len(expected)
    for component, independent in zip(result['components'], expected):
        vertices = component['vertices']
        assert vertices == independent['vertices'] and component['forced_pairs'] == independent['forced_pairs']
        potentials = dict(component['potentials'])
        assert set(potentials) == set(vertices)
        root = min(vertices)
        for v, path in component['paths']:
            boundary, exponents = sum_edges(edges, path)
            assert boundary == ({} if v == root else {root: -1, v: 1}) and exponents == potentials[v]
        vectors = component['cycles']
        assert len(vectors) == len(component['cycle_edges'])
        for vector, terms in zip(vectors, component['cycle_edges']):
            boundary, exponents = sum_edges(edges, terms)
            assert not boundary and exponents == vector
        # Every source cycle must be present or zero; no omitted constraints.
        literal_cycles = set()
        for edge in edges:
            if edge['u'] not in potentials:
                continue
            vector = tuple(x - y + int(k == edge['generator']) for k, (x, y) in enumerate(zip(potentials[edge['u']], potentials[edge['v']])))
            if any(vector):
                literal_cycles.add(vector)
        assert literal_cycles == {tuple(v) for v in vectors}
        rows = component['basis']
        assert len(rows) == independent['rank'] and divisor(rows, len(rows)) == independent['divisor']
        assert len(rows) == len(component['basis_combinations'])
        for row, coefficients in zip(rows, component['basis_combinations']):
            assert len(coefficients) == len(vectors)
            assert row == [sum(c * v[k] for c, v in zip(coefficients, vectors)) for k in range(3)]
        assert all(contains(rows, v) for v in vectors)
        if component['forced_pairs']:
            assert component['certificate']['pair'] == component['forced_pairs'][0]
            certificate_guard(edges, component['certificate'])
        else:
            assert component['certificate'] is None
    forced = sorted(pair for component in expected for pair in component['forced_pairs'])
    assert result['forced_pairs'] == forced
    assert result['status'] == ('EXCLUDED_COMMUTING_EXTENSION' if forced else 'ABSTRACT_FINITE_COMMUTING_EXTENSION_EXISTS_NOT_KEY')
    return expected


def bounded_oracle(n, edges):
    maps = list(permutations(range(n)))
    allowed = [[p for p in maps if all(p[e['u']] == e['v'] for e in edges if e['generator'] == j)] for j in range(3)]
    count = 0
    for candidate in product(*allowed):
        if all(all(p[q[x]] == q[p[x]] for x in range(n)) for p, q in combinations(candidate, 2)):
            count += 1
    return count


def corpus_guard(raw):
    assert list(raw) == ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
    assert list(map(len, raw.values())) == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    assert sum(map(len, raw.values())) == 1036
    assert all(type(x) is int and 0 <= x < 83 for row in raw.values() for x in row)


def source_guard(raw, full, reported_edges):
    assert reported_edges == extract(raw, full)


def basis_guard(row, coefficients, vectors):
    assert len(coefficients) == len(vectors)
    assert row == [sum(c * v[k] for c, v in zip(coefficients, vectors)) for k in range(3)]


def status_guard(nodes, edges, status):
    forced = any(c['forced_pairs'] for c in independent_graph(nodes, edges))
    assert status == ('EXCLUDED_COMMUTING_EXTENSION' if forced else 'ABSTRACT_FINITE_COMMUTING_EXTENSION_EXISTS_NOT_KEY')


def negatives():
    results = []
    def reject(name, action):
        try:
            action()
        except AssertionError:
            results.append(name)
            return
        raise AssertionError('Accepted corrupted artifact: ' + name)
    square = [{'u': 0, 'v': 1, 'generator': 0}, {'u': 0, 'v': 2, 'generator': 1},
              {'u': 1, 'v': 3, 'generator': 1}, {'u': 2, 'v': 4, 'generator': 0}]
    certificate = {'pair': [3, 4], 'edge_coefficients': [[0, 1], [1, -1], [2, 1], [3, -1]]}
    certificate_guard(square, certificate)
    broken = [dict(e) for e in square]
    broken[3]['generator'] = 2
    reject('bad_source_edge', lambda: certificate_guard(broken, certificate))
    bad_terms = dict(certificate, edge_coefficients=[[0, 2], [1, -1], [2, 1], [3, -1]])
    reject('nonzero_generator_sum', lambda: certificate_guard(square, bad_terms))
    reject('wrong_boundary', lambda: certificate_guard(square, dict(certificate, pair=[2, 4])))
    reject('altered_basis_coefficient', lambda: basis_guard([1, 0, 0], [0, 1], [[2, 0, 0], [3, 0, 0]]))
    def false_member():
        assert contains([[2, 0, 0]], [1, 0, 0])
    reject('false_membership_result', false_member)
    separate = [{'u': 0, 'v': 1, 'generator': 0}, {'u': 2, 'v': 3, 'generator': 0}]
    def merged_components():
        assert [c['vertices'] for c in independent_graph(list(range(4)), separate)] == [[0, 1, 2, 3]]
    reject('merged_distinct_components', merged_components)
    gap = [{'u': 0, 'v': 1, 'generator': 0}, {'u': 1, 'v': 2, 'generator': 0},
           {'u': 0, 'v': 2, 'generator': 1}, {'u': 2, 'v': 0, 'generator': 1}]
    assert bounded_oracle(3, gap) == 0 and not any(c['forced_pairs'] for c in independent_graph([0, 1, 2], gap))
    reject('bounded_UNSAT_as_universal_exclusion', lambda: status_guard([0, 1, 2], gap, 'EXCLUDED_COMMUTING_EXTENSION'))
    raw = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    changed = {name: row[:] for name, row in raw.items()}
    changed['W1'].pop()
    reject('missing_full_corpus_cell', lambda: corpus_guard(changed))
    return results


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N76|2026103076|{role}|{i}'.encode()).digest()[:8], 'big')


def group_guard(case):
    i = case['index']
    moduli = ((5,), (7,), (25,), (83,), (5, 5, 5), (4, 6), (2, 2, 2, 2))[i % 7]
    coords = list(product(*(range(m) for m in moduli)))
    rng = random.Random(seed('group', i))
    shifts = [[rng.randrange(m) for m in moduli] for _ in range(3)]
    labels = list(range(len(coords)))
    rng.shuffle(labels)
    observed = sorted(rng.sample(range(len(coords)), len(coords) if i % 2 == 0 else max(2, len(coords) // 2)))
    assert case['moduli'] == list(moduli) and case['shifts'] == shifts and case['coordinate_labels'] == labels
    assert case['key_sha256'] == digest([list(moduli), shifts, labels])
    assert case['observed_coordinates'] == observed and case['nodes'] == sorted(labels[x] for x in observed)
    expected = []
    for j in range(3):
        for x in observed:
            translated = tuple((coords[x][k] + shifts[j][k]) % m for k, m in enumerate(moduli))
            y = coords.index(translated)
            if y in observed:
                expected.append({'u': labels[x], 'v': labels[y], 'generator': j})
    assert case['edges'] == expected and not case['analysis']['forced_pairs']
    inverse = {label: coords[x] for x, label in enumerate(labels)}
    for component in case['analysis']['components']:
        root = component['vertices'][0]
        for v, exponents in component['potentials']:
            predicted = tuple((inverse[root][k] + sum(exponents[j] * shifts[j][k] for j in range(3))) % m
                              for k, m in enumerate(moduli))
            assert predicted == inverse[v]


def overlap_guard(case):
    raw, i = case['raw'], case['index']
    corpus_guard(raw)
    rng = random.Random(seed('overlap', i))
    shifts = [rng.randrange(83) for _ in range(3)]
    labels = list(range(83))
    rng.shuffle(labels)
    assert case['shifts'] == shifts and case['coordinate_labels'] == labels
    assert case['raw_sha256'] == digest(raw) and case['key_sha256'] == digest([shifts, labels])
    constraints = []
    for j, (a, start, b, other, length) in enumerate(WINDOWS):
        constraints.extend([((a, start + t), (b, other + t), shifts[j]) for t in range(length)])
    reconstructed = {}
    for name, row in raw.items():
        for t in range(len(row)):
            root = name, t
            if root in reconstructed:
                continue
            reconstructed[root] = rng.randrange(83)
            stack = [root]
            while stack:
                x = stack.pop()
                for a, b, shift in constraints:
                    if x == a:
                        y, displacement = b, shift
                    elif x == b:
                        y, displacement = a, -shift
                    else:
                        continue
                    target = (reconstructed[x] + displacement) % 83
                    if y in reconstructed:
                        assert reconstructed[y] == target
                    else:
                        reconstructed[y] = target
                        stack.append(y)
    assert raw == {name: [labels[reconstructed[name, t]] for t in range(len(row))] for name, row in raw.items()}
    assert not case['analysis']['forced_pairs']
    for full in (False, True):
        for edge in extract(raw, full):
            assert (labels.index(edge['v']) - labels.index(edge['u'])) % 83 == shifts[edge['generator']]


def controls_guard(raw, controls):
    pinned = json.loads((ROOT / 'results/conditional_gap.json').read_text())['mask_fixed_indices']
    expected = json.loads((ROOT / 'results/joint_reserve_language.json').read_text())['raw_control_metadata']
    assert len(controls) == 16
    for i, candidate in enumerate(controls):
        corpus_guard(candidate)
        assert digest(candidate) == expected[i]['raw_sha256']
        for name, row in raw.items():
            cut = 2 * len(row) // 3
            assert Counter(row[:cut]) == Counter(candidate[name][:cut])
            assert Counter(row[cut:]) == Counter(candidate[name][cut:])
            assert all(candidate[name][t] == row[t] for t in pinned[name])
            assert all(a != b for a, b in zip(candidate[name], candidate[name][1:]))


def main():
    result_path = ROOT / 'results/commuting_extension.json'
    result = json.loads(result_path.read_text())
    for name, h in result['hashes'].items():
        assert sha(ROOT / name) == h
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    corpus_guard(corpus)
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sha(ROOT / 'results/conditional_gap.json') == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    assert sha(ROOT / 'results/joint_reserve_language.json') == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    detailed = json.loads(gzip.decompress((ROOT / result['details']).read_bytes()))
    assert len(detailed['lattice_fixtures']) == 256 and len(detailed['group_positives']) == 128
    assert len(detailed['overlap_positives']) == 16 and len(detailed['bounded_cases']) == 64
    assert len(detailed['actual_and_controls']) == 17 and len(detailed['invariances']) == 16
    pre = json.loads((ROOT / 'results/commuting_extension_preflight.json').read_text())
    for name, h in pre['hashes'].items():
        assert sha(ROOT / name) == h
    assert pre['status'] == 'PASS_EXACT_LATTICE_GROUP_OVERLAP_BOUNDED_AND_MUTATION_PREFLIGHT'
    assert pre['actual_or_control_cases_at_checkpoint'] == 0
    frozen = {name: (detailed[name] if name not in ('actual_and_controls', 'invariances') else [])
              for name in ('lattice_fixtures', 'group_positives', 'overlap_positives', 'bounded_cases', 'actual_and_controls', 'invariances', 'negatives')}
    assert digest(frozen) == pre['fixtures_sha256']
    assert detailed['negatives'] == pre['negative_fixtures'] == negatives()
    for case in detailed['lattice_fixtures']:
        rng = random.Random(seed('lattice', case['index']))
        expected_rows = [[rng.randint(-5, 5) for _ in range(3)] for _ in range(case['index'] % 9)]
        rows = case['vectors']
        assert rows == expected_rows and len(case['tests']) == 16
        b = case['basis']
        for row, coefficients in zip(b, case['basis_combinations']):
            assert row == [sum(c * v[k] for c, v in zip(coefficients, rows)) for k in range(3)]
        assert rank(rows) == rank(b) and divisor(rows, rank(rows)) == divisor(b, rank(b))
        for vector, coefficients in case['tests']:
            assert vector == [rng.randint(-8, 8) for _ in range(3)]
            assert (coefficients is not None) == contains(rows, vector)
            if coefficients is not None:
                assert vector == [sum(c * v[k] for c, v in zip(coefficients, rows)) for k in range(3)]
    triple_lists = {}
    for n in (3, 4):
        maps = list(permutations(range(n)))
        triple_lists[n] = [triple for triple in product(maps, repeat=3)
                           if all(all(a[b[x]] == b[a[x]] for x in range(n)) for a, b in combinations(triple, 2))]
    for section in ('group_positives', 'overlap_positives', 'bounded_cases'):
        for case in detailed[section]:
            validate(case['nodes'], case['edges'], case['analysis'])
            if section != 'bounded_cases':
                assert not case['analysis']['forced_pairs']
                group_guard(case) if section == 'group_positives' else overlap_guard(case)
            else:
                i = case['index']
                n = 3 if i < 32 else 4
                assert case['nodes'] == list(range(n))
                rng = random.Random(seed('bounded', i))
                maps = rng.choice(triple_lists[n]) if i % 2 == 0 else [rng.sample(range(n), n) for _ in range(3)]
                assert case['supplied_maps'] == [list(p) for p in maps] and case['maps_sha256'] == digest([list(p) for p in maps])
                expected_edges = [{'u': x, 'v': maps[j][x], 'generator': j} for j in range(3) for x in rng.sample(range(n), n // 2)]
                assert case['edges'] == expected_edges
                count = bounded_oracle(len(case['nodes']), case['edges'])
                assert count == case['bounded_completion_count']
                assert not count or not case['analysis']['forced_pairs']
    controls_guard(corpus, detailed['controls'])
    for i, case in enumerate(detailed['actual_and_controls']):
        assert case['index'] == i
        raw = corpus if case['index'] == 0 else detailed['controls'][case['index'] - 1]
        assert case['raw_sha256'] == digest(raw)
        for split in ('prefix', 'full'):
            edges = extract(raw, split == 'full')
            source_guard(raw, split == 'full', case[split]['edges'])
            validate(list(range(83)), edges, case[split]['analysis'])
    for i, case in enumerate(detailed['invariances']):
        assert case['index'] == i
        mapping = case['mapping']
        assert sorted(mapping) == list(range(83))
        expected_mapping = list(range(83))
        random.Random(seed('global', i)).shuffle(expected_mapping)
        assert mapping == expected_mapping
        raw = {name: [mapping[x] for x in row] for name, row in corpus.items()}
        for split in ('prefix', 'full'):
            edges = extract(raw, split == 'full')
            validate(list(range(83)), edges, case[split])
            actual = detailed['actual_and_controls'][0][split]['analysis']['forced_pairs']
            assert case[split]['forced_pairs'] == sorted(sorted([mapping[u], mapping[v]]) for u, v in actual)
    summary = {split: {'status': detailed['actual_and_controls'][0][split]['analysis']['status'],
                       'actual_forced_pairs': len(detailed['actual_and_controls'][0][split]['analysis']['forced_pairs']),
                       'control_forced_pairs': [len(c[split]['analysis']['forced_pairs']) for c in detailed['actual_and_controls'][1:]]}
               for split in ('prefix', 'full')}
    assert result['summary'] == summary and result['canonical_cells'] == 1036
    assert result['actual_control_analyses'] == 34 and result['invariance_analyses'] == 32
    assert result['plaintext_key_fits'] == result['HTTP_requests'] == 0
    audit_path = ROOT / 'results/commuting_extension_audit.json'
    assert not audit_path.exists()
    audit = {'status': 'PASS_INDEPENDENT_INTEGER_SOURCE_COMMUTING_EXTENSION_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(result_path), 'details_sha256': sha(ROOT / result['details']),
             'checker_sha256': sha(__file__), 'summary': result['summary'],
             'scope': 'Independent DFS, exact rational rank and integer-minor lattice membership, all forced pairs and source-edge certificates. No historical key/plaintext recovery.'}
    audit_path.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N76 independent audit', sha(audit_path), flush=True)


if __name__ == '__main__':
    main()
