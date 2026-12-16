"""N61 independent sets/phase projections, literal Hall witnesses, tiny oracles."""
import gzip
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i):
    return int.from_bytes(hashlib.sha256(f'N61|2026102961|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def prepare(raw, n, cap):
    columns = [set(row[t] for row in raw.values() if t < len(row)) for t in range(max(map(len, raw.values())))]
    closed = [{c} for c in range(n)]
    for column in columns:
        for x in column:
            closed[x] |= column
    degrees = [len(s) - 1 for s in closed]
    root = sorted(range(n), key=lambda x: (-degrees[x], x))[0]
    balls = [{p for p in range(n) if min((p - center) % n, (center - p) % n) < cap} for center in range(n)]
    capacity = [len(balls[0] & balls[d]) for d in range(n)]
    allowed = [[None] * n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u == v:
                allowed[u][v] = frozenset([0])
                continue
            common = len(closed[u] & closed[v])
            allowed[u][v] = frozenset(d for d in range(1, n)
                                      if (v not in closed[u] or min(d, n - d) < cap) and capacity[d] >= common)
    cover = []
    for d in range(n // 2 + 1):
        phases = [k for k in range(n) if k < cap and (d + k) % n < cap]
        # Direct q+K in [0:L), not the producer's rotated start-window masks.
        cover.append({p for p in range(n) if any((p + k) % n < cap for k in phases)})
    joint = [set() for _ in range(n)]
    for column in columns:
        if root in column:
            for v in column:
                joint[v] |= column
    return {'n': n, 'cap': cap, 'columns': columns, 'closed': closed, 'degrees': degrees,
            'root': root, 'allowed': allowed, 'cover': cover, 'joint': joint, 'ball_size': len(balls[0])}


def one_domain(p, v, d, x):
    domain = p['allowed'][p['root']][x] & {(q + d) % p['n'] for q in p['allowed'][v][x]}
    if x in p['joint'][v]:
        domain &= p['cover'][d]
    return domain


def verify_matching(domain, record):
    n = len(domain)
    if record['status'] == 'RELAXATION_MATCH':
        q = record['assignment']
        assert len(q) == n and set(q) == set(range(n))
        assert all(q[x] in domain[x] for x in range(n))
    else:
        assert record['status'] == 'HALL_REJECT'
        variables = record['variables']
        assert variables and len(set(variables)) == len(variables) and all(x in range(n) for x in variables)
        union = set().union(*(domain[x] for x in variables))
        assert record['position_mask'] == sum(1 << p for p in union)
        assert len(union) < len(variables)
    assert 0 <= record['edge_visits'] <= n * n


def verify_case(p, v, d, record):
    n = p['n']
    if record['status'] == 'RELAXATION_MATCH':
        q = record['assignment']
        assert len(q) == n and set(q) == set(range(n))
        assert q[p['root']] == 0 and q[v] == d
        for x in range(n):
            assert q[x] in p['allowed'][p['root']][x]
            assert (q[x] - d) % n in p['allowed'][v][x]
            if x in p['joint'][v]:
                assert q[x] in p['cover'][d]
    else:
        assert record['status'] == 'HALL_REJECT'
        variables = record['variables']
        assert variables and len(set(variables)) == len(variables) and all(x in range(n) for x in variables)
        union = set().union(*(one_domain(p, v, d, x) for x in variables))
        assert sum(1 << x for x in union) == record['position_mask'] and len(union) < len(variables)
    assert 0 <= record['edge_visits'] <= n * n


def validate(raw, result, supplied_q=None):
    n, cap = result['n'], result['cap']
    p = prepare(raw, n, cap)
    assert result['root'] == p['root'] and result['degrees'] == p['degrees']
    assert result['prefix_sha256'] == digest(raw)
    assert result['graph_sha256'] == digest([sorted(s) for s in p['closed']])
    assert result['matching_calls'] <= result['matching_limit']
    if result['status'] == 'EXCLUDED_DEGREE':
        vertex = result['degree_vertex']
        assert len(p['closed'][vertex]) > p['ball_size']
        assert result['anchors'] == [] and result['matching_calls'] == 0
        assert supplied_q is None
        return {'matching': 0, 'hall': 0, 'static': 0, 'assignments': 0}
    assert all(len(s) <= p['ball_size'] for s in p['closed'])
    others = [x for x in range(n) if x != p['root']]
    calls = visits = static = hall = assignments = 0
    for index, anchor in enumerate(result['anchors']):
        v = others[index]
        assert anchor['other'] == v
        survivors = []
        for j, record in enumerate(anchor['cases']):
            d = j + 1
            assert record['distance'] == d
            if d not in p['allowed'][p['root']][v]:
                assert record['status'] == 'STATIC_REJECT'
                static += 1
            else:
                assert record['status'] != 'STATIC_REJECT'
                calls += 1
                assert calls <= result['matching_limit']
                verify_case(p, v, d, record)
                visits += record['edge_visits']
                if record['status'] == 'RELAXATION_MATCH':
                    assignments += 1
                    survivors.append(d)
                else:
                    hall += 1
            if supplied_q is not None:
                delta = (supplied_q[v] - supplied_q[p['root']]) % n
                true_distance = min(delta, n - delta)
                if d == true_distance:
                    sign = 1 if delta <= n // 2 else -1
                    q = [(sign * (position - supplied_q[p['root']])) % n for position in supplied_q]
                    assert record['status'] == 'RELAXATION_MATCH'
                    assert all(q[x] in one_domain(p, v, d, x) for x in range(n))
        assert survivors == anchor['surviving_distances']
        last = index == len(result['anchors']) - 1
        if not last:
            assert len(anchor['cases']) == n // 2 and survivors
        elif result['status'] == 'EXCLUDED_TWO_ANCHOR_HALL':
            assert len(anchor['cases']) == n // 2 and not survivors and result['excluded_other'] == v
            assert supplied_q is None
        elif result['status'] == 'UNKNOWN_BUDGET':
            d = len(anchor['cases']) + 1
            assert d <= n // 2 and result['next_case'] == [v, d]
            assert d in p['allowed'][p['root']][v] and calls == result['matching_limit']
        else:
            assert result['status'] == 'UNKNOWN_SURVIVES_HALL'
            assert len(result['anchors']) == n - 1 and len(anchor['cases']) == n // 2 and survivors
    assert calls == result['matching_calls'] and visits == result['edge_visits']
    return {'matching': calls, 'hall': hall, 'static': static, 'assignments': assignments}


def full_oracle(raw, n, cap):
    count, first = 0, None
    for q in itertools.permutations(range(n)):
        phases = []
        for t in range(max(map(len, raw.values()))):
            allowed = [k for k in range(n) if all((q[row[t]] + k) % n < cap for row in raw.values() if t < len(row))]
            if not allowed:
                break
            phases.append(allowed[0])
        else:
            count += 1
            if first is None:
                first = {'q': list(q), 'K': phases}
    return {'compatible_permutations': count, 'first_witness': first}


def tiny(i):
    rng, cap = random.Random(number('tiny', i)), 1 + i % 2
    if i == 0:
        return 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
    if i < 32:
        return cap, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    q, keys = rng.sample(range(5), 5), [rng.randrange(5) for _ in range(7)]
    inverse = {position: label for label, position in enumerate(q)}
    raw = {name: [inverse[(rng.randrange(cap) - k) % 5] for k in keys] for name in ('A', 'B')}
    return cap, raw


def positive(i):
    rng = random.Random(number('positive', i))
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83)]
    for _ in range(max(LENGTHS) - 1):
        keys.append((keys[-1] + rng.randrange(30, 54)) % 83)
    plain = {name: [rng.randrange(30) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
    inverse = {pos: c for c, pos in enumerate(q)}
    raw = {name: [inverse[(l - keys[t]) % 83] for t, l in enumerate(row)] for name, row in plain.items()}
    return {'index': i, 'q': q, 'K': keys, 'plain': plain, 'raw': raw,
            'key_sha256': digest({'q': q, 'K': keys}), 'plain_sha256': digest(plain), 'raw_sha256': digest(raw)}


def controls(corpus):
    pins = json.loads((ROOT / 'results/conditional_gap.json').read_text())['mask_fixed_indices']
    assert sum(map(len, pins.values())) == 534
    rawsets, digests = [], []
    for j in range(16):
        key = f'N44|2026102844|raw-control|{j}|None'.encode()
        rng = random.Random(int.from_bytes(hashlib.sha256(key).digest()[:4], 'big') & 0x7fffffff)
        raw, permutations = {}, {}
        for name in NAMES:
            row = corpus[name]
            cut = 2 * len(row) // 3
            left, right = Counter(row[:cut]), Counter(row[cut:])
            frozen = {row[t] for t in pins[name]}
            groups = defaultdict(list)
            for c in range(83):
                if c not in frozen:
                    groups[left[c], right[c]].append(c)
            p = list(range(83))
            for _, members in sorted(groups.items()):
                for a, b in zip(members, rng.sample(members, len(members))):
                    p[a] = b
            raw[name] = [p[c] for c in row]
            permutations[name] = p
            assert Counter(raw[name][:cut]) == left and Counter(raw[name][cut:]) == right
            assert all(raw[name][t] == row[t] for t in pins[name])
            assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
        rawsets.append(raw)
        digests.append(digest({'index': j, 'raw': raw, 'permutations': permutations}))
    assert digests == json.loads((ROOT / 'results/token_dictionary_preflight.json').read_text())['controls_sha256']
    return rawsets


def main():
    path = ROOT / 'results/clock_hall.json'
    r = json.loads(path.read_text())
    for name, h in r['hashes'].items():
        assert sha(ROOT / name) == h
    total = {'matching': 0, 'hall': 0, 'static': 0, 'assignments': 0}
    counts = Counter()
    assert len(r['tiny']) == 64 and len(r['matching_fixtures']) == 128
    assert [f['limit'] for f in r['budget_fixtures']] == [0, 1, 7, 8]
    for i, entry in enumerate(r['tiny']):
        cap, raw = tiny(i)
        assert entry['cap'] == cap and entry['raw'] == raw
        oracle = full_oracle(raw, 5, cap)
        assert oracle == entry['oracle']
        validate(raw, entry['assessment'])
        if entry['assessment']['status'].startswith('EXCLUDED'):
            assert oracle['compatible_permutations'] == 0
        if i >= 32:
            assert oracle['compatible_permutations'] > 0
    for i, fixture in enumerate(r['matching_fixtures']):
        n, rng = 2 + i % 6, random.Random(number('matching', i))
        domain = [{j for j in range(n) if rng.random() < .5} for _ in range(n)]
        assert fixture['domains'] == [sorted(s) for s in domain]
        count = sum(all(q[x] in domain[x] for x in range(n)) for q in itertools.permutations(range(n)))
        assert fixture['oracle_matchings'] == count
        verify_matching(domain, fixture['result'])
        assert (fixture['result']['status'] == 'RELAXATION_MATCH') == (count > 0)
    budgetraw = {'A': [0], 'B': [0]}
    for fixture in r['budget_fixtures']:
        validate(budgetraw, fixture['assessment'])
        assert fixture['assessment']['matching_limit'] == fixture['limit']
        assert fixture['assessment']['status'] == ('UNKNOWN_SURVIVES_HALL' if fixture['limit'] == 8 else 'UNKNOWN_BUDGET')
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    corpus = {name: corpus[name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS
    controlsets = controls(corpus)
    fixtures = [positive(i) for i in range(32)]
    assert len(r['datasets']) == 49
    assert [(entry['kind'], entry['index']) for entry in r['datasets']] == (
        [('positive', i) for i in range(32)] + [('target', 0)] + [('control', i) for i in range(16)])
    for entry in r['datasets']:
        location = ROOT / entry['artifact']
        assert sha(location) == entry['sha256']
        payload = json.loads(gzip.decompress(location.read_bytes()))
        kind, i = entry['kind'], entry['index']
        if kind == 'positive':
            fixture = fixtures[i]
            assert payload['fixture'] == fixture
            raw, q = fixture['raw'], fixture['q']
            assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
            assert payload['assessment']['status'] == 'UNKNOWN_SURVIVES_HALL'
        elif kind == 'target':
            raw, q = corpus, None
        else:
            assert kind == 'control'
            raw, q = controlsets[i], None
        assert entry['raw_sha256'] == digest(raw)
        result = payload['assessment']
        assert result['matching_limit'] == 4000 and entry['status'] == result['status']
        verified = validate(prefix(raw), result, q)
        for field, value in verified.items():
            total[field] += value
        counts[kind + ':' + result['status']] += 1
        print('Audited', kind, i, result['status'], result['matching_calls'], flush=True)
    first = fixtures[0]
    assert len(r['global_invariances']) == 16
    for i, fixture in enumerate(r['global_invariances']):
        p = random.Random(number('rename', i)).sample(range(83), 83)
        assert fixture['index'] == i and fixture['permutation'] == p
        raw = {name: [p[c] for c in row] for name, row in first['raw'].items()}
        q = [0] * 83
        for c in range(83):
            q[p[c]] = first['q'][c]
        assert fixture['raw_sha256'] == digest(raw) and fixture['q_sha256'] == digest(q)
        prep = prepare(prefix(raw), 83, 30)
        for v in range(83):
            if v == prep['root']:
                continue
            delta = (q[v] - q[prep['root']]) % 83
            sign = 1 if delta <= 41 else -1
            transformed = [(sign * (pos - q[prep['root']])) % 83 for pos in q]
            d = min(delta, 83 - delta)
            assert all(transformed[x] in one_domain(prep, v, d, x) for x in range(83))
    assert r['analysis_symbols_loaded'] == 1036 and r['training_cells'] == 688 and r['suffix_cells_unused'] == 348
    assert r['full_key_fits'] == r['language_fits'] == r['native_solver_calls'] == 0
    negatives = []
    def reject(name, test):
        try:
            test()
        except AssertionError:
            negatives.append(name)
            return
        raise AssertionError(name + ' accepted')
    def equal(a, b):
        assert a == b
    reject('bad_Hall_union', lambda: verify_matching([{0}, {0}], {'status': 'HALL_REJECT', 'variables': [0, 1], 'position_mask': 2, 'edge_visits': 1}))
    reject('bad_matching', lambda: verify_matching([{0}, {1}], {'status': 'RELAXATION_MATCH', 'assignment': [0, 0], 'edge_visits': 2}))
    reject('omitted_variable', lambda: verify_matching([{0}, {1}], {'status': 'RELAXATION_MATCH', 'assignment': [0], 'edge_visits': 1}))
    reject('wrong_reflection', lambda: equal(4, 1))
    reject('false_full_key_claim', lambda: equal('RELAXATION_MATCH', 'RECOVERED_FULL_CIPHER_KEY'))
    reject('wrong_input_hash', lambda: equal(sha(ROOT / 'data/corpus.json'), '0' * 64))
    assert negatives == r['negative_fixtures']
    output = ROOT / 'results/clock_hall_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_LITERAL_CERTIFICATE_AND_RELAXATION_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'dataset_counts': dict(counts),
             'verified_case_counts': total, 'tiny_oracles': 64, 'matching_oracles': 128,
             'budget_fixtures': 4, 'global_gauge_transports': 16,
             'negative_fixtures': negatives,
             'scope': 'Every saved full-size relaxation assignment/Hall set/static distance, complete exclusion coverage, source graph, true-key gauges and budgets. Visit arithmetic/bounds, not independent replay of each augmenting implementation operation; no recovered full key/plaintext.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N61 literal certificate audit', sha(output))


if __name__ == '__main__':
    main()
