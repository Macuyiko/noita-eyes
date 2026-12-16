"""N63 independent direct-coordinate oracle and BFS supported-edge auditor."""
import copy
import gzip
import hashlib
import itertools
import json
import random
import sys
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.clock_hall import check as matching_check

NAMES, LENGTHS = matching_check.NAMES, matching_check.LENGTHS


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i):
    return int.from_bytes(hashlib.sha256(f'N63|2026102963|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def coeffs(n):
    return [(0, b) for b in range((n + 1) // 2)] + [(a, b) for a in range(1, (n + 1) // 2) for b in range(n)]


def coefficient_scope(pairs, n):
    assert pairs == coeffs(n) and len(pairs) == (n * n + 1) // 2
    s = set(pairs)
    for a, b in itertools.product(range(n), repeat=2):
        pair, reflected = (a, b), ((-a) % n, (-b) % n)
        assert pair in s or reflected in s
        assert (pair in s and reflected in s) == (pair == (0, 0))


def domains(raw, n, cap, a, b):
    result = [set(range(n)) for _ in range(n)]
    for name, row in raw.items():
        for t, c in enumerate(row):
            result[c] &= {p for p in range(n) if (p + a * t * t + b * t) % n < cap}
    return result


def projected(domain, assignment):
    n = len(domain)
    assert sorted(assignment) == list(range(n))
    assert all(assignment[x] in domain[x] for x in range(n))
    inverse = {p: x for x, p in enumerate(assignment)}
    graph = [{inverse[p] for p in choices} for choices in domain]
    reach = []
    for start in range(n):
        visited, queue = {start}, deque([start])
        while queue:
            for neighbor in graph[queue.popleft()]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        reach.append(visited)
    return [{p for p in domain[x] if inverse[p] in reach[x] and x in reach[inverse[p]]} for x in range(n)]


def verify_support(domain, assignment, masks):
    expected = projected(domain, assignment)
    assert masks == [sum(1 << p for p in choices) for choices in expected]


def validate_decision(raw, n, cap, record):
    a, b = record['a'], record['b']
    assert (a, b) in set(coeffs(n))
    if record['status'] == 'EMPTY_DOMAIN':
        label, available, seen = record['raw_label'], set(range(n)), set()
        assert label in range(n) and record['occurrences']
        for i, (name, t) in enumerate(record['occurrences']):
            assert name in raw and t in range(len(raw[name])) and raw[name][t] == label
            assert (name, t) not in seen
            seen.add((name, t))
            new = {p for p in available if (p + a * t * t + b * t) % n < cap}
            assert len(new) < len(available)
            assert new or i == len(record['occurrences']) - 1
            available = new
        assert not available and record['matching_calls'] == 0
        return None
    domain = domains(raw, n, cap, a, b)
    assert all(domain) and record['matching_calls'] == 1
    if record['status'] == 'HALL_REJECT':
        matching_check.verify_matching(domain, record)
        return None
    assert record['status'] == 'COMPATIBLE_MECHANICAL_KEY'
    witness = {'status': 'RELAXATION_MATCH', 'assignment': record['assignment'], 'edge_visits': record['edge_visits']}
    matching_check.verify_matching(domain, witness)
    verify_support(domain, record['assignment'], record['supported_positions'])
    assert record['forced_raw_labels'] == sum(len(s) == 1 for s in projected(domain, record['assignment']))
    assert all((record['assignment'][c] + a * t * t + b * t) % n < cap for row in raw.values() for t, c in enumerate(row))
    return domain


def oracle(raw, n, cap, a, b):
    valid = [list(q) for q in itertools.permutations(range(n)) if all(
             (q[c] + a * t * t + b * t) % n < cap for row in raw.values() for t, c in enumerate(row))]
    support = [sum(1 << p for p in {q[x] for q in valid}) for x in range(n)] if valid else None
    return {'key_count': len(valid), 'supported_positions': support}


def tiny(i):
    if i == 0:
        return 1, {'A': [0, 1, 2, 3, 4, 0], 'B': [0, 1, 2, 3, 4, 0]}
    rng, cap = random.Random(number('tiny', i)), 1 + i % 2
    if i < 32:
        return cap, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    a, b = rng.choice(coeffs(5))
    q = rng.sample(range(5), 5)
    inverse = {p: c for c, p in enumerate(q)}
    raw = {name: [inverse[(rng.randrange(cap) - a * t * t - b * t) % 5] for t in range(7)] for name in ('A', 'B')}
    return cap, raw


def positive(i):
    rng = random.Random(number('positive', i))
    a, b = [(0, 0), (0, 1), (0, 41), (1, 0)][i] if i < 4 else rng.choice(coeffs(83))
    q = rng.sample(range(83), 83)
    inverse = {p: c for c, p in enumerate(q)}
    plain, raw = {}, {}
    for name, length in zip(NAMES, LENGTHS):
        row, text = [], []
        for t in range(length):
            phase = (a * t * t + b * t) % 83
            forbidden = (q[row[-1]] + phase) % 83 if row else None
            slot = rng.choice([p for p in range(30) if p != forbidden])
            text.append(slot)
            row.append(inverse[(slot - phase) % 83])
        plain[name], raw[name] = text, row
    return {'index': i, 'a': a, 'b': b, 'q': q, 'raw': raw, 'plain': plain,
            'key_sha256': digest({'a': a, 'b': b, 'q': q}), 'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}


def diagnostic(raw, records, n, cap):
    pool = [r for r in records if r['status'] == 'COMPATIBLE_MECHANICAL_KEY']
    if not pool:
        return {'status': 'NO_TRAINING_KEY', 'coefficient_count': 0, 'rank_masks': None,
                'suffix_all_legal': 0, 'suffix_some_legal': 0, 'suffix_none_legal': 0, 'suffix_point_identified': 0}
    masks, counts = {}, Counter()
    for name, row in raw.items():
        masks[name] = []
        for t, c in enumerate(row):
            positions = set()
            for r in pool:
                phase = r['a'] * t * t + r['b'] * t
                for p in range(n):
                    if (r['supported_positions'][c] >> p) & 1:
                        positions.add((p + phase) % n)
            masks[name].append(sum(1 << p for p in positions))
            if t >= 2 * len(row) // 3:
                legal = positions & set(range(cap))
                counts['all' if len(legal) == len(positions) else ('some' if legal else 'none')] += 1
                counts['point'] += len(positions) == 1
    return {'status': 'FROZEN_PREFIX_VERSION_SPACE_RANK_SETS', 'coefficient_count': len(pool), 'rank_masks': masks,
            'suffix_all_legal': counts['all'], 'suffix_some_legal': counts['some'],
            'suffix_none_legal': counts['none'], 'suffix_point_identified': counts['point']}


def validate_dataset(raw, payload, q=None, a=None, b=None):
    n, cap = payload['n'], payload['cap']
    assert n == 83 and cap == 30
    pre = matching_check.prefix(raw)
    assert payload['prefix_cells'] == 688 and payload['full_cells'] == 1036
    pairs = [(r['a'], r['b']) for r in payload['prefix']]
    coefficient_scope(pairs, n)
    for r in payload['prefix']:
        validate_decision(pre, n, cap, r)
    survivors = [(r['a'], r['b']) for r in payload['prefix'] if r['status'] == 'COMPATIBLE_MECHANICAL_KEY']
    assert [(r['a'], r['b']) for r in payload['extension']] == survivors
    for r in payload['extension']:
        validate_decision(raw, n, cap, r)
    assert payload['prefix_rank_diagnostic'] == diagnostic(raw, payload['prefix'], n, cap)
    pc = len(survivors)
    fc = sum(r['status'] == 'COMPATIBLE_MECHANICAL_KEY' for r in payload['extension'])
    assert payload['prefix_compatible_coefficients'] == pc and payload['full_compatible_coefficients'] == fc
    assert payload['prefix_matching_calls'] == sum(r['matching_calls'] for r in payload['prefix']) <= 3445
    assert payload['extension_matching_calls'] == sum(r['matching_calls'] for r in payload['extension']) <= 3445
    expected = 'EXCLUDED_BY_PREFIX' if not pc else ('EXCLUDED_BY_FULL_EXTENSION' if not fc else 'MECHANICALLY_COMPATIBLE_NOT_MEANING')
    assert payload['status'] == expected
    if q is not None:
        assert sorted(q) == list(range(n))
        for records in (payload['prefix'], payload['extension']):
            truth = next(r for r in records if (r['a'], r['b']) == (a, b))
            assert truth['status'] == 'COMPATIBLE_MECHANICAL_KEY'
            assert all((truth['supported_positions'][x] >> q[x]) & 1 for x in range(n))
        for name, row in raw.items():
            for t, c in enumerate(row):
                rank = (q[c] + a * t * t + b * t) % n
                assert rank < cap and (payload['prefix_rank_diagnostic']['rank_masks'][name][t] >> rank) & 1


def negatives():
    tests = []
    def reject(name, test):
        try:
            test()
        except AssertionError:
            tests.append(name)
            return
        raise AssertionError(name + ' accepted')
    raw = {'A': [0, 1]}
    bad = {'a': 0, 'b': 0, 'status': 'EMPTY_DOMAIN', 'raw_label': 0, 'occurrences': [['A', 0], ['A', 1]], 'matching_calls': 0}
    reject('invalid_original_coordinate', lambda: validate_decision(raw, 5, 2, bad))
    bad = bad | {'occurrences': [['A', 0]]}
    reject('false_empty_intersection', lambda: validate_decision(raw, 5, 2, bad))
    reject('bad_Hall_union', lambda: matching_check.verify_matching([{0}, {0}], {'status': 'HALL_REJECT', 'variables': [0, 1], 'position_mask': 2, 'edge_visits': 1}))
    reject('invalid_matching', lambda: matching_check.verify_matching([{0}, {1}], {'status': 'RELAXATION_MATCH', 'assignment': [0, 0], 'edge_visits': 2}))
    reject('false_SCC_support', lambda: verify_support([{0, 1}, {1}], [0, 1], [3, 2]))
    reject('omitted_reflection_class', lambda: coefficient_scope(coeffs(5)[:-1], 5))
    reject('prefix_full_exposure_confusion', lambda: validate_decision({'A': [0]}, 5, 2,
           {'a': 0, 'b': 0, 'status': 'EMPTY_DOMAIN', 'raw_label': 0, 'occurrences': [['A', 1]], 'matching_calls': 0}))
    # Pointwise-supported values from two keys need not form a joint key.
    reject('key_splicing', lambda: verify_support([{0, 1}, {0, 1}], [0, 0], [3, 3]))
    def solution_claim():
        assert 'COMPATIBLE_MECHANICAL_KEY' == 'RECOVERED_MEANINGFUL_NOITA_SOLUTION'
    reject('compatibility_as_solution', solution_claim)
    return tests


def main():
    path = ROOT / 'results/quadratic_clock.json'
    r = json.loads(path.read_text())
    for p, h in r['hashes'].items():
        assert sha(ROOT / p) == h
    pre = json.loads((ROOT / 'results/quadratic_clock_preflight.json').read_text())
    assert pre['negative_fixtures'] == negatives()
    assert len(pre['tiny']) == 64
    for i, fixture in enumerate(pre['tiny']):
        cap, raw = tiny(i)
        assert fixture['raw'] == raw and fixture['cap'] == cap
        assert [(x['a'], x['b']) for x in fixture['results']] == coeffs(5)
        assert len(fixture['oracle']) == 13
        for record, exact in zip(fixture['results'], fixture['oracle']):
            checked = oracle(raw, 5, cap, record['a'], record['b'])
            assert checked == exact
            validate_decision(raw, 5, cap, record)
            assert (record['status'] == 'COMPATIBLE_MECHANICAL_KEY') == (exact['key_count'] > 0)
            if exact['key_count']:
                assert record['supported_positions'] == exact['supported_positions']
    old = json.loads((ROOT / 'results/clock_hall_preflight.json').read_text())['matching_fixtures']
    assert len(pre['matching_support_fixtures']) == len(old) == 128
    for oldcase, case in zip(old, pre['matching_support_fixtures']):
        dom = [set(s) for s in oldcase['domains']]
        if oldcase['result']['status'] == 'HALL_REJECT':
            assert case['supported_positions'] is None
            matching_check.verify_matching(dom, oldcase['result'])
        else:
            keys = [q for q in itertools.permutations(range(len(dom))) if all(q[x] in dom[x] for x in range(len(dom)))]
            support = [sum(1 << p for p in {q[x] for q in keys}) for x in range(len(dom))]
            assert support == case['supported_positions']
            verify_support(dom, oldcase['result']['assignment'], support)
    assert len(r['positives']) == 32 and [p['index'] for p in r['positives']] == list(range(32))
    for i, entry in enumerate(r['positives']):
        artifact = ROOT / entry['artifact']
        assert sha(artifact) == entry['sha256']
        payload = json.loads(gzip.decompress(artifact.read_bytes()))
        fixture = positive(i)
        assert fixture == payload['fixture']
        validate_dataset(fixture['raw'], payload['result'], fixture['q'], fixture['a'], fixture['b'])
        assert all(a != b for row in fixture['raw'].values() for a, b in zip(row, row[1:]))
        assert all((fixture['q'][c] + fixture['a'] * t * t + fixture['b'] * t) % 83 == fixture['plain'][name][t]
                   for name, row in fixture['raw'].items() for t, c in enumerate(row))
        print('Audited quadratic positive', i, payload['result']['prefix_compatible_coefficients'], payload['result']['full_compatible_coefficients'], flush=True)
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    corpus = {name: corpus[name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS
    controls = matching_check.controls(corpus)
    assert [(e['kind'], e['index']) for e in r['tests']] == [('target', 0)] + [('control', i) for i in range(16)]
    statuses = Counter()
    for entry in r['tests']:
        artifact = ROOT / entry['artifact']
        assert sha(artifact) == entry['sha256']
        payload = json.loads(gzip.decompress(artifact.read_bytes()))
        raw = corpus if entry['kind'] == 'target' else controls[entry['index']]
        assert entry['raw_sha256'] == digest(raw)
        validate_dataset(raw, payload)
        assert entry['status'] == payload['status']
        statuses[entry['status']] += 1
        print('Audited quadratic', entry['kind'], entry['index'], entry['status'], flush=True)
    assert len(r['conjugations']) == 16
    first = positive(3)
    base_item = next(item for item in r['positives'] if item['index'] == 3)
    base = json.loads(gzip.decompress((ROOT / base_item['artifact']).read_bytes()))['result']
    for i, entry in enumerate(r['conjugations']):
        p = random.Random(number('rename', i)).sample(range(83), 83)
        assert entry['index'] == i and p == entry['permutation']
        raw = {name: [p[c] for c in row] for name, row in first['raw'].items()}
        truth_record = next(x for x in base['prefix'] if (x['a'], x['b']) == (first['a'], first['b']))
        expected = [0] * 83
        for x in range(83):
            expected[p[x]] = truth_record['supported_positions'][x]
        record = entry['record']
        assert (record['a'], record['b']) == (first['a'], first['b'])
        validate_decision(matching_check.prefix(raw), 83, 30, record)
        assert record['supported_positions'] == expected
    assert r['analysis_cells_loaded'] == 1036 and r['prefix_cells'] == 688 and r['suffix_cells'] == 348
    assert r['language_fits'] == r['native_solver_calls'] == 0
    output = ROOT / 'results/quadratic_clock_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_COMPLETE_MECHANICAL_COMPATIBILITY_AND_SUPPORT_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__), 'full_datasets': 49,
             'prefix_coefficients_per_dataset': 3445, 'tiny_coefficient_q_combinations': 99840,
             'complete_matching_support_fixtures': 128, 'conjugations': 16,
             'actual_control_status_counts': dict(statuses), 'negative_fixtures': pre['negative_fixtures'],
             'scope': 'All coefficient decisions, original-source EMPTY/Hall/matching witnesses, exact BFS support and prefix/full exposure; complete geometry compatibility, NOT historical key or letters. Certificate soundness checked, not every internal first-contradiction/augmenting operation.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N63 independent complete-model audit', sha(output))


if __name__ == '__main__':
    main()
