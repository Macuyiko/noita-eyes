"""N67 independent literal-set/source replay and complete tiny subset oracle."""
import gzip
import hashlib
import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.clock_hall.check import controls

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i):
    return int.from_bytes(hashlib.sha256(f'N67|2026102967|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def prefix(raw):
    return {name: row[:len(row) * 2 // 3] for name, row in raw.items()}


def source_graph(raw, n):
    g = [set() for _ in range(n)]
    for name, row in raw.items():
        for t, x in enumerate(row):
            for other in raw.values():
                if t < len(other) and other[t] != x:
                    g[x].add(other[t])
    h = [set(range(n)) - {x} - g[x] for x in range(n)]
    return g, h


def hole(h, witness, a, b):
    left, right = witness['A'], witness['B']
    assert len(left) == a and len(right) == b and len(set(left)) == a and len(set(right)) == b
    assert left == sorted(left) and right == sorted(right) and 0 in left
    assert not (set(left) & set(right))
    assert all(x in range(len(h)) for x in left + right)
    assert all(y in h[x] for x in left for y in right)


def replay(h, a, b, limit=1000000):
    n, trace = len(h), hashlib.sha256()
    counters = {key: 0 for key in ('nodes', 'branches', 'core_rounds', 'cardinality_prunes', 'core_prunes', 'solutions', 'limit_hits')}
    witness = None
    assert all(x not in neighbors and all(x in h[y] for y in neighbors) for x, neighbors in enumerate(h))
    def emit(value):
        trace.update((json.dumps(value, separators=(',', ':')) + '\n').encode())
    def recurse(selected, available, possible, needed):
        nonlocal witness
        assert selected == sorted(selected) and len(set(selected)) == len(selected) and selected[0] == 0
        assert available == sorted(available) and all(x > selected[-1] for x in available)
        assert not (set(selected) & possible)
        if counters['nodes'] == limit:
            counters['limit_hits'] += 1
            emit(['budget', selected, available, sorted(possible), needed])
            return 'UNKNOWN_BUDGET'
        assert counters['nodes'] < limit
        counters['nodes'] += 1
        emit(['enter', selected, available, sorted(possible), needed])
        if needed == 0:
            if len(possible) >= b:
                witness = {'A': selected[:], 'B': sorted(possible)[:b]}
                hole(h, witness, a, b)
                counters['solutions'] += 1
                emit(['sat', witness['A'], witness['B']])
                return 'SAT_NECESSARY_HOLE'
            counters['cardinality_prunes'] += 1
            emit(['cardinality'])
            return 'UNSAT_PINNED_HOLE'
        if len(available) < needed or len(possible) < b:
            counters['cardinality_prunes'] += 1
            emit(['cardinality'])
            return 'UNSAT_PINNED_HOLE'
        while True:
            retained_left = [x for x in available if len(h[x].intersection(possible)) >= b]
            left_set = set(retained_left)
            retained_right = {y for y in possible if len(h[y].intersection(left_set)) >= needed}
            counters['core_rounds'] += 1
            emit(['reduce', retained_left, sorted(retained_right)])
            if len(retained_left) < needed or len(retained_right) < b:
                counters['core_prunes'] += 1
                emit(['core'])
                return 'UNSAT_PINNED_HOLE'
            if retained_left == available and retained_right == possible:
                break
            available, possible = retained_left, retained_right
        for j in range(len(available)):
            counters['branches'] += 1
            x = available[j]
            status = recurse(selected + [x], available[j + 1:], possible.intersection(h[x]), needed - 1)
            if status != 'UNSAT_PINNED_HOLE':
                return status
        emit(['exhaust'])
        return 'UNSAT_PINNED_HOLE'
    status = recurse([0], list(range(1, n)), h[0].copy(), a - 1)
    return {'n': n, 'a': a, 'b': b, 'root': 0, 'limit': limit, 'status': status, 'witness': witness,
            'counters': counters, 'transcript_sha256': trace.hexdigest(), 'complement_sha256': digest([sorted(s) for s in h])}


def oracle(h, a, b):
    count, tested, first = 0, 0, None
    for rest in itertools.combinations(range(1, len(h)), a - 1):
        left = [0] + list(rest)
        unused = sorted(set(range(len(h))) - set(left))
        for right in itertools.combinations(unused, b):
            tested += 1
            if all(y in h[x] for x in left for y in right):
                count += 1
                if first is None:
                    first = {'A': left, 'B': list(right)}
    return {'complete_disjoint_subsets': tested, 'hole_count': count, 'first_witness': first}


def graph_fixture(i):
    n, rng = 4 + i % 5, random.Random(number('graph', i))
    a = 1 + i % (n // 2)
    b = 1 + (i // 4) % (n - a)
    h = [set() for _ in range(n)]
    for x in range(n):
        for y in range(x + 1, n):
            if rng.random() < .5:
                h[x].add(y)
                h[y].add(x)
    return n, a, b, h


def positive(i, small=False):
    n, cap = ((7, 2) if i % 2 == 0 else (9, 3)) if small else (83, 30)
    names, lengths = (('A', 'B'), (20, 21)) if small else (NAMES, LENGTHS)
    rng = random.Random(number('small' if small else 'positive', i))
    q = rng.sample(list(range(n)), n)
    keys = [rng.randrange(n) for _ in range(max(lengths))]
    inverse = {p: x for x, p in enumerate(q)}
    raw, plain = {}, {}
    for name, length in zip(names, lengths):
        row, slots = [], []
        for t in range(length):
            forbidden = (q[row[-1]] + keys[t]) % n if row else None
            slot = rng.choice([s for s in range(cap) if s != forbidden])
            slots.append(slot)
            row.append(inverse[(slot - keys[t]) % n])
        raw[name], plain[name] = row, slots
    return {'index': i, 'small': small, 'n': n, 'cap': cap, 'q': q, 'K': keys, 'raw': raw, 'plain': plain,
            'key_sha256': digest({'q': q, 'K': keys}), 'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}


def verify_fixture(fixture):
    n, cap, q, keys, raw = (fixture[k] for k in ('n', 'cap', 'q', 'K', 'raw'))
    assert sorted(q) == list(range(n))
    for name, row in raw.items():
        assert [(q[x] + keys[t]) % n for t, x in enumerate(row)] == fixture['plain'][name]
        assert all(s in range(cap) for s in fixture['plain'][name])
        assert all(x != y for x, y in zip(row, row[1:]))
    a = (n - 2 * cap + 2) // 2
    b = n - 2 * cap + 2 - a
    coords = [(p - q[0]) % n for p in q]
    witness = {'A': [x for x, p in enumerate(coords) if p < a],
               'B': [x for x, p in enumerate(coords) if a + cap - 1 <= p <= n - cap]}
    _, h = source_graph(prefix(raw), n)
    hole(h, witness, a, b)
    return witness


def scope(payload):
    assert (payload['n'], payload['cap'], payload['a'], payload['b'], payload['root']) == (83, 30, 12, 13, 0)
    assert payload['decision']['limit'] == 1000000 and payload['prefix_cells'] == 688


def validate(raw, payload, n, cap, limit=1000000):
    a = (n - 2 * cap + 2) // 2
    b = n - 2 * cap + 2 - a
    assert (payload['n'], payload['cap'], payload['a'], payload['b'], payload['root']) == (n, cap, a, b, 0)
    assert payload['prefix_sha256'] == digest(raw) and payload['prefix_cells'] == sum(map(len, raw.values()))
    g, h = source_graph(raw, n)
    assert payload['graph_sha256'] == digest([sorted(s) for s in g])
    decision = replay(h, a, b, limit)
    assert payload['decision'] == decision
    if decision['witness']:
        hole(h, decision['witness'], a, b)
        # Original-column check, not just trust in the stored graph.
        A, B = set(decision['witness']['A']), set(decision['witness']['B'])
        for t in range(max(map(len, raw.values()))):
            col = {row[t] for row in raw.values() if t < len(row)}
            assert not (A & col and B & col)
    if n == 83:
        scope(payload)
    return decision


def budget_graph(empty=False):
    h = [set() for _ in range(7)]
    if not empty:
        for x in (0, 1, 2):
            for y in (3, 4, 5, 6):
                h[x].add(y)
                h[y].add(x)
    return h


def negatives():
    result = []
    def reject(name, run):
        try:
            run()
        except AssertionError:
            result.append(name)
            return
        raise AssertionError(name + ' accepted')
    h = budget_graph()
    reject('overlapping_hole', lambda: hole(h, {'A': [0, 1, 2], 'B': [2, 3, 4]}, 3, 3))
    reject('missing_root', lambda: hole(h, {'A': [1, 2], 'B': [3, 4, 5]}, 2, 3))
    reject('nonedge_as_hole_edge', lambda: hole(h, {'A': [0, 3], 'B': [1, 4]}, 2, 2))
    reject('lost_A_order', lambda: hole(h, {'A': [0, 2, 1], 'B': [3, 4, 5]}, 3, 3))
    valid = {'n': 83, 'cap': 30, 'a': 12, 'b': 13, 'root': 0, 'decision': {'limit': 1000000}, 'prefix_cells': 688}
    reject('wrong_dimensions', lambda: scope(valid | {'b': 12}))
    reject('wrong_budget', lambda: scope(valid | {'decision': {'limit': 1000001}}))
    def unknown_exclusion():
        d = replay(h, 3, 3, 0)
        assert d['status'] == 'UNSAT_PINNED_HOLE' and d['counters']['limit_hits'] == 0
    reject('UNKNOWN_as_UNSAT', unknown_exclusion)
    def wrong_source_edge():
        raw = {'A': [0, 1], 'B': [2, 3]}
        graph, _ = source_graph(raw, 4)
        assert 1 in graph[0]
    reject('wrong_original_column_edge', wrong_source_edge)
    return result


def main():
    path = ROOT / 'results/bipartite_clock.json'
    r = json.loads(path.read_text())
    for name, h in r['hashes'].items():
        assert sha(ROOT / name) == h
    pre = json.loads((ROOT / 'results/bipartite_clock_preflight.json').read_text())
    assert pre['negative_fixtures'] == negatives()
    assert len(pre['graphs']) == 128 and len(pre['small_clocks']) == 64
    for i, case in enumerate(pre['graphs']):
        n, a, b, h = graph_fixture(i)
        assert (case['n'], case['a'], case['b']) == (n, a, b) and case['H'] == [sorted(s) for s in h]
        exact = oracle(h, a, b)
        assert case['oracle'] == exact and case['decision'] == replay(h, a, b)
        assert (case['decision']['status'] == 'SAT_NECESSARY_HOLE') == (exact['hole_count'] > 0)
    for i, case in enumerate(pre['small_clocks']):
        fixture = positive(i, True)
        assert case['fixture'] == fixture
        assert verify_fixture(fixture) == case['given_hole']
        d = validate(prefix(fixture['raw']), case['assessment'], fixture['n'], fixture['cap'])
        assert d['status'] == 'SAT_NECESSARY_HOLE'
    assert len(pre['budget_fixtures']) == 8
    for case in pre['budget_fixtures']:
        assert case['decision'] == replay(budget_graph(case['empty']), 3, 3, case['limit'])
    assert [(c['empty'], c['limit']) for c in pre['budget_fixtures']] == [(empty, limit) for empty in (False, True) for limit in (0, 1, 7, 8)]
    assert len(r['positives']) == 32
    nodes, statuses = 0, Counter()
    for i, entry in enumerate(r['positives']):
        location = ROOT / entry['artifact']
        assert sha(location) == entry['sha256']
        payload = json.loads(gzip.decompress(location.read_bytes()))
        fixture = positive(i)
        assert payload['fixture'] == fixture and entry['index'] == i
        assert payload['given_hole'] == verify_fixture(fixture)
        d = validate(prefix(fixture['raw']), payload['assessment'], 83, 30)
        assert entry['status'] == d['status'] and entry['nodes'] == d['counters']['nodes']
        assert d['status'] != 'UNSAT_PINNED_HOLE', 'A given valid clock was excluded'
        print('Audited biclique positive', i, d['status'], d['counters']['nodes'], flush=True)
    assert len(r['conjugations']) == 16
    base = positive(0)
    for i, record in enumerate(r['conjugations']):
        p = random.Random(number('rename', i)).sample(range(83), 83)
        assert record['index'] == i and record['permutation'] == p
        renamed = {name: [p[x] for x in row] for name, row in base['raw'].items()}
        q = [0] * 83
        for x in range(83):
            q[p[x]] = base['q'][x]
        transported = base | {'q': q, 'raw': renamed}
        assert record['hole'] == verify_fixture(transported)
        assert record['raw_sha256'] == digest(renamed)
    passed = all(x['status'] == 'SAT_NECESSARY_HOLE' for x in r['positives'])
    assert r['positive_gate'] == ('PASS_NECESSARY_HOLE_DECISION' if passed else 'FAILED_POSITIVE_DECISION_GATE')
    if passed:
        corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
        corpus = {name: corpus[name] for name in NAMES}
        assert tuple(map(len, corpus.values())) == LENGTHS
        raw_controls = controls(corpus)
        assert [(x['kind'], x['index']) for x in r['tests']] == [('target', 0)] + [('control', i) for i in range(16)]
        for entry in r['tests']:
            raw = corpus if entry['kind'] == 'target' else raw_controls[entry['index']]
            location = ROOT / entry['artifact']
            assert sha(location) == entry['sha256'] and entry['raw_sha256'] == digest(raw)
            payload = json.loads(gzip.decompress(location.read_bytes()))
            d = validate(prefix(raw), payload, 83, 30)
            assert entry['status'] == d['status'] and entry['nodes'] == d['counters']['nodes']
            nodes += d['counters']['nodes']
            statuses[d['status']] += 1
            print('Audited biclique', entry['kind'], entry['index'], d['status'], d['counters']['nodes'], flush=True)
    else:
        assert r['tests'] == []
    assert r['analysis_cells_loaded'] == 1036 and r['prefix_cells'] == 688 and r['suffix_cells_unused'] == 348
    assert r['language_fits'] == r['full_key_fits'] == r['native_solver_calls'] == 0
    output = ROOT / 'results/bipartite_clock_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_PINNED_HOLE_COMPLETE_SEARCH_SOURCE_AND_SCOPE_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'tiny_graphs': 128, 'small_known_clocks': 64,
             'full_known_clocks': 32, 'conjugations': 16, 'actual_control_nodes': nodes,
             'actual_control_status_counts': dict(statuses), 'negative_fixtures': negatives(),
             'scope': 'Full independent literal-set search replay and exact transcript/counter agreement, every graph/clock/hole/scope/hash. UNSAT only refutes this pinned-hole necessity; SAT is NOT a compatible clock key. No plaintext meaning recovered.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N67 independent source/search audit', sha(output))


if __name__ == '__main__':
    main()
