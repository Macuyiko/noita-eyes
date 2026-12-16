"""N71 source-grounded literal certificates; imports no producer/maxflow."""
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
SCOPE = {'n': 83, 'caps': [26, 27, 30], 'reset': 0, 'ordinary_first_symbols': True,
         'prefix_rule': 'floor(2*n/3) per panel', 'meaning': 'NONCOMMUTING_LOOPLESS_REGULAR_RELAXATION_NOT_ADDITIVE_KEY'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N71|2026102971|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def prefix(raw):
    return {name: row[:len(row) * 2 // 3] for name, row in raw.items()}


def sources(raw, reset=0):
    found = {}
    for name, row in raw.items():
        for t, (previous, current) in enumerate(zip([reset] + row, row)):
            edge = previous, current
            if edge not in found:
                found[edge] = {'edge': [previous, current], 'cell': [name, t],
                               'predecessor_position': None if t == 0 else t - 1, 'reset': t == 0}
    return [found[edge] for edge in sorted(found)]


def validate(edges, n, cap, result):
    observed = set(map(tuple, edges))
    assert 1 <= cap < n and all(0 <= u < n and 0 <= v < n for u, v in observed)
    assert result['n'] == n and result['cap'] == cap and result['edge_count'] == len(observed)
    status = result['status']
    if status == 'EXCLUDED_OBSERVED_SELF_LOOP':
        assert (result['loop'], result['loop']) in observed
        assert result['permutations'] is None
        return
    assert not any(u == v for u, v in observed)
    outgoing = [sum(u == i for u, _ in observed) for i in range(n)]
    incoming = [sum(v == i for _, v in observed) for i in range(n)]
    if status == 'EXCLUDED_OBSERVED_DEGREE':
        assert result['direction'] in ('in', 'out') and result['vertex'] in range(n)
        k = result['vertex']
        actual = sorted(v for u, v in observed if u == k) if result['direction'] == 'out' else sorted(u for u, v in observed if v == k)
        assert result['neighbors'] == actual and len(actual) > cap and result['permutations'] is None
        return
    assert max(outgoing + incoming) <= cap
    rows, columns = [cap - d for d in outgoing], [cap - d for d in incoming]
    R = n * cap - len(observed)
    assert R == sum(rows) == sum(columns) == result['required_flow']
    added = result['added_edges']
    assert added == sorted(added) and len(added) == len(set(map(tuple, added))) == result['flow_value']
    assert all(u != v and (u, v) not in observed and 0 <= u < n and 0 <= v < n for u, v in added)
    added_out = Counter(u for u, _ in added)
    added_in = Counter(v for _, v in added)
    assert all(added_out[u] <= rows[u] and added_in[u] <= columns[u] for u in range(n))
    if status == 'EXCLUDED_REGULAR_COMPLETION_CUT':
        cut = result['cut']
        left, right = cut['left'], cut['right']
        assert left == sorted(set(left)) and right == sorted(set(right))
        assert all(u in range(n) for u in left + right)
        capacity = sum(rows[u] for u in range(n) if u not in left)
        capacity += len([(u, v) for u in left for v in range(n) if v not in right and u != v and (u, v) not in observed])
        capacity += sum(columns[v] for v in right)
        assert capacity == cut['capacity'] == len(added) < R and result['permutations'] is None
        return
    assert status == 'SAT_NONCOMMUTING_RELAXATION_NOT_ADDITIVE_KEY'
    assert result['flow_value'] == R and result['cut'] is None
    completion = observed | set(map(tuple, added))
    assert all(sum(u == i for u, _ in completion) == sum(v == i for _, v in completion) == cap for i in range(n))
    permutations = result['permutations']
    assert len(permutations) == cap
    all_edges = []
    for permutation in permutations:
        assert sorted(permutation) == list(range(n)) and all(u != v for u, v in enumerate(permutation))
        all_edges.extend(enumerate(permutation))
    assert len(all_edges) == len(set(all_edges)) == n * cap and set(all_edges) == completion


def validate_case(raw, payload, caps, n, reset):
    assert payload['n'] == n and payload['reset'] == reset and payload['caps'] == caps
    assert payload['raw_sha256'] == digest(raw) and payload['source_edges'] == sources(raw, reset)
    assert payload['cells'] == sum(map(len, raw.values()))
    assert len(payload['results']) == len(caps)
    edges = [source['edge'] for source in payload['source_edges']]
    assert payload['observed_outdegree_max'] == max(sum(u == i for u, _ in edges) for i in range(n))
    assert payload['observed_indegree_max'] == max(sum(v == i for _, v in edges) for i in range(n))
    for cap, result in zip(caps, payload['results']):
        validate(edges, n, cap, result)


def oracle_graphs(n):
    cells = [(u, v) for u in range(n) for v in range(n) if u != v]
    regular = {cap: [] for cap in range(1, n)}
    for mask in range(1 << len(cells)):
        edges = [edge for bit, edge in enumerate(cells) if mask & (1 << bit)]
        counts = [sum(u == i for u, _ in edges) for i in range(n)] + [sum(v == i for _, v in edges) for i in range(n)]
        if len(set(counts)) == 1 and counts[0] in regular:
            regular[counts[0]].append(mask)
    return cells, regular


def check_tiny(records):
    offset, statuses = 0, Counter()
    for n in (3, 4):
        cells, regular = oracle_graphs(n)
        for mask in range(1 << len(cells)):
            edges = [list(edge) for bit, edge in enumerate(cells) if mask & (1 << bit)]
            for cap in range(1, n):
                record = records[offset]
                assert (record['n'], record['mask'], record['cap']) == (n, mask, cap)
                expected = any(mask & larger == mask for larger in regular[cap])
                validate(edges, n, cap, record['result'])
                actual = record['result']['status'] == 'SAT_NONCOMMUTING_RELAXATION_NOT_ADDITIVE_KEY'
                assert actual == expected
                statuses[record['result']['status']] += 1
                offset += 1
    assert offset == len(records) == 12416
    return dict(statuses)


def positive(i):
    rng = random.Random(seed('positive', i))
    q = rng.sample(list(range(83)), 83)
    s = rng.sample(list(range(1, 83)), 26)
    plain = {name: [rng.randrange(26) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
    inverse = {j: c for c, j in enumerate(q)}
    raw = {}
    for name in NAMES:
        current, row = 0, []
        for p in plain[name]:
            current = inverse[(q[current] + s[p]) % 83]
            row.append(current)
        raw[name] = row
    return {'index': i, 'q': q, 's': s, 'plain': plain, 'raw': raw, 'key_sha256': digest({'q': q, 's': s}),
            'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}


def check_positive(fixture):
    q, s = fixture['q'], fixture['s']
    assert sorted(q) == list(range(83)) and len(s) == len(set(s)) == 26 and all(0 < k < 83 for k in s)
    for name, row in fixture['raw'].items():
        previous = 0
        for t, current in enumerate(row):
            assert (q[current] - q[previous]) % 83 == s[fixture['plain'][name][t]]
            previous = current
    inv = {j: c for c, j in enumerate(q)}
    edges = {tuple(source['edge']) for source in sources(prefix(fixture['raw']))}
    for cap in (26, 27, 30):
        support = s + [k for k in range(1, 83) if k not in s][:cap - 26]
        graph = {(u, inv[(q[u] + k) % 83]) for u in range(83) for k in support}
        assert len(graph) == 83 * cap and edges <= graph
        assert all(sum(u == i for u, _ in graph) == sum(v == i for _, v in graph) == cap for i in range(83))


def controls(raw):
    mask = ROOT / 'results/conditional_gap.json'
    old = ROOT / 'results/joint_reserve_language.json'
    assert sha(mask) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    assert sha(old) == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    pinned = json.loads(mask.read_text())['mask_fixed_indices']
    expected = json.loads(old.read_text())['raw_control_metadata']
    output = []
    for i in range(16):
        k = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{i}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng, candidate = random.Random(k), {}
        for name in NAMES:
            row = raw[name]
            split = 2 * len(row) // 3
            train, suffix = Counter(row[:split]), Counter(row[split:])
            protected = {row[t] for t in pinned[name]}
            signatures = sorted({(train[c], suffix[c]) for c in range(83) if c not in protected})
            rename = list(range(83))
            for signature in signatures:
                members = [c for c in range(83) if c not in protected and (train[c], suffix[c]) == signature]
                shuffled = rng.sample(members, len(members))
                for c, image in zip(members, shuffled):
                    rename[c] = image
            candidate[name] = [rename[c] for c in row]
            assert Counter(candidate[name][:split]) == train and Counter(candidate[name][split:]) == suffix
            assert all(candidate[name][t] == row[t] for t in pinned[name])
            assert all(a != b for a, b in zip(candidate[name], candidate[name][1:]))
        assert digest(candidate) == expected[i]['raw_sha256']
        output.append(candidate)
    return output


def negatives():
    good = {'n': 3, 'cap': 1, 'edge_count': 2, 'added_edges': [[2, 0]], 'permutations': [[1, 2, 0]],
            'required_flow': 1, 'flow_value': 1, 'cut': None, 'status': 'SAT_NONCOMMUTING_RELAXATION_NOT_ADDITIVE_KEY'}
    edges = [[0, 1], [1, 2]]
    validate(edges, 3, 1, good)
    raw = {'A': [1, 2]}
    case = {'n': 3, 'reset': 0, 'caps': [1], 'cells': 2, 'raw_sha256': digest(raw), 'source_edges': sources(raw),
            'observed_outdegree_max': 1, 'observed_indegree_max': 1, 'results': [good]}
    validate_case(raw, case, [1], 3, 0)
    names = []
    def reject(name, function):
        try:
            function()
        except AssertionError:
            names.append(name)
            return
        raise AssertionError(name + ' accepted')
    bad_source = json.loads(json.dumps(case))
    bad_source['source_edges'][0]['cell'][1] = 1
    reject('bad_source', lambda: validate_case(raw, bad_source, [1], 3, 0))
    reject('false_degree', lambda: validate(edges, 3, 1, good | {'status': 'EXCLUDED_OBSERVED_DEGREE', 'direction': 'out', 'vertex': 0, 'neighbors': [1], 'permutations': None}))
    cut = {'n': 3, 'cap': 1, 'edge_count': 2, 'added_edges': [], 'permutations': None, 'required_flow': 1,
           'flow_value': 0, 'cut': {'left': [2], 'right': [0, 1], 'capacity': 0}, 'status': 'EXCLUDED_REGULAR_COMPLETION_CUT'}
    validate([[0, 1], [1, 0]], 3, 1, cut)
    reject('false_cut', lambda: validate([[0, 1], [1, 0]], 3, 1, cut | {'cut': {'left': [], 'right': [], 'capacity': 0}}))
    reject('duplicate_permutation', lambda: validate(edges, 3, 1, good | {'permutations': [[1, 1, 0]]}))
    reject('fixed_point', lambda: validate(edges, 3, 1, good | {'permutations': [[0, 2, 1]]}))
    reject('missing_observed_edge', lambda: validate(edges, 3, 1, good | {'permutations': [[2, 0, 1]]}))
    reject('wrong_cap_reset_scope', lambda: validate_case(raw, case | {'caps': [2], 'reset': 1}, [1], 3, 0))
    reject('UNKNOWN_as_exclusion', lambda: validate(edges, 3, 1, good | {'status': 'EXCLUDED_UNKNOWN'}))
    return names


def main():
    path = ROOT / 'results/transition_completion.json'
    r = json.loads(path.read_text())
    assert r['scope'] == SCOPE and r['status'] == 'FINISHED_NECESSARY_COMPLETION_AUDIT_PENDING'
    for name, h in r['hashes'].items():
        assert sha(ROOT / name) == h
    pre = json.loads((ROOT / 'results/transition_completion_preflight.json').read_text())
    for name, h in pre['hashes'].items():
        assert sha(ROOT / name) == h
    assert sha(ROOT / pre['tiny_artifact']) == pre['tiny_artifact_sha256']
    records = json.loads(gzip.decompress((ROOT / pre['tiny_artifact']).read_bytes()))
    assert check_tiny(records) == pre['tiny_status_counts'] and pre['negative_fixtures'] == negatives()
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert list(corpus) == list(NAMES) and tuple(map(len, corpus.values())) == LENGTHS
    cases = [(f'positive{i}', positive(i)) for i in range(32)]
    cases += [('actual', {'raw': corpus})] + [(f'control{i}', {'raw': raw}) for i, raw in enumerate(controls(corpus))]
    assert len(cases) == len(r['cases']) == 49
    statuses, total, source_cells = Counter(), 0, 0
    for (name, fixture), entry in zip(cases, r['cases']):
        assert entry['name'] == name and sha(ROOT / entry['artifact']) == entry['sha256']
        payload = json.loads(gzip.decompress((ROOT / entry['artifact']).read_bytes()))
        if name.startswith('positive'):
            assert payload['given_key'] == fixture
            check_positive(fixture)
        else:
            assert payload['given_key'] is None
        raw = prefix(fixture['raw'])
        validate_case(raw, payload, [26, 27, 30], 83, 0)
        assert payload['full_raw_sha256'] == digest(fixture['raw']) and payload['cells'] == 688
        assert payload['supplied_key_sha256'] == (fixture['key_sha256'] if name.startswith('positive') else None)
        assert entry['statuses'] == [result['status'] for result in payload['results']]
        if name.startswith('positive'):
            assert all(status == 'SAT_NONCOMMUTING_RELAXATION_NOT_ADDITIVE_KEY' for status in entry['statuses'])
        statuses.update(entry['statuses'])
        total += len(payload['results'])
        source_cells += payload['cells']
        print('Audited N71', name, payload['observed_outdegree_max'], payload['observed_indegree_max'], entry['statuses'], flush=True)
    assert total == 147 and r['full_systems'] == 147 and r['actual_key_or_language_fits'] == 0 and r['analysis_cells_loaded'] == 1036
    first = cases[0][1]
    first_sources = sources(prefix(first['raw']))
    assert len(r['renamings']) == 16
    for i, entry in enumerate(r['renamings']):
        permutation = [0] + random.Random(seed('rename', i)).sample(range(1, 83), 82)
        raw = {name: [permutation[c] for c in row] for name, row in first['raw'].items()}
        q = [0] * 83
        for c in range(83):
            q[permutation[c]] = first['q'][c]
        transported = {tuple([permutation[source['edge'][0]], permutation[source['edge'][1]]]) for source in first_sources}
        assert transported == {tuple(source['edge']) for source in sources(prefix(raw))}
        changed = first | {'raw': raw, 'q': q}
        check_positive(changed)
        assert entry == {'index': i, 'permutation': permutation, 'raw_sha256': digest(raw), 'q_sha256': digest(q)}
    output = ROOT / 'results/transition_completion_audit.json'
    assert not output.exists()
    output.write_text(json.dumps({'status': 'PASS_EXACT_NECESSARY_TRANSITION_COMPLETION_AUDIT_NOT_SOLUTION',
                                 'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'full_systems': total,
                                 'tiny_graph_cap_cases': 12416, 'tiny_status_counts': pre['tiny_status_counts'],
                                 'full_status_counts': dict(statuses), 'prefix_source_cells_checked': source_cells,
                                 'scope': 'Literal source degree/cut/regular completion and derangements. Surviving noncommuting witnesses are not cyclic autokey q/s or plaintext; no historical authenticity/meaning.'}, indent=2) + '\n')
    print('PASS N71 independent audit', sha(output), flush=True)


if __name__ == '__main__':
    main()
