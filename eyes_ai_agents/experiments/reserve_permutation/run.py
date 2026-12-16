"""N49 finite validation only; never constructs a Noita model or calls SAT."""
import hashlib
import itertools
import json
import random
from collections import Counter

import engine as e
import check
from engine import ROOT, digest, sha


def tiny_case(i, raw):
    records = []
    for H in range(5):
        labels = [b for b in range(5) if b != H]
        physical_hist = Counter()
        for reserve in itertools.permutations(labels):
            for image in itertools.permutations(range(1, 5)):
                support, _ = e.physical_support(raw, [H] + list(reserve), [0] + list(image))
                physical_hist['ZERO' if support is None else str(len(support))] += 1
        info = e.tokens(raw, H, 5)
        if info['status'] == 'REJECTED_TOP_ZERO':
            assert physical_hist == {'ZERO': 576}
            records.append({'top': H, 'status': info['status'], 'physical_histogram': dict(physical_hist),
                            'membership_histogram': {'ZERO': 24}, 'physical_keys': 576, 'F_keys': 0,
                            'A_assignments': 0, 'satisfying_assignments': 0, 'token_sha256': digest(info)})
            continue
        s = e.layout(4, info['T'], 2)
        cnf = list(e.clauses(s, info['observations']))
        hist, required_rows, satisfied = Counter(), [], 0
        for F in itertools.permutations(range(4)):
            F = list(F)
            needed = e.required(info, F)
            hist[str(len(needed))] += 1
            key = {'top': H, 'labels': labels, 'F': F, 'A': needed}
            can = e.canonical(key)
            support, codes = e.physical_support(raw, can['initial'], can['R'])
            assert support == can['selectors']
            assert {name: e.encode(row, can['initial'], can['R']) for name, row in codes.items()} == raw
            required_rows.append([F, needed, digest(codes)])
            for mask in range(16):
                A = [b for b in range(4) if mask & (1 << b)]
                val = e.assignment(s, F, A)
                yes = all(any(val[abs(lit)] == (lit > 0) for lit in row) for row in cnf)
                assert yes == (len(A) <= 2 and set(needed) <= set(A))
                satisfied += yes
        assert dict(physical_hist) == {k: 24 * v for k, v in hist.items()}
        records.append({'top': H, 'status': 'EQUIVALENT', 'physical_histogram': dict(physical_hist),
                        'membership_histogram': dict(hist), 'physical_keys': 576, 'F_keys': 24,
                        'A_assignments': 384, 'satisfying_assignments': satisfied, 'token_sha256': digest(info),
                        'required_sha256': digest(required_rows), 'cnf': e.stream_summary(s, info['observations'])})
    return {'index': i, 'raw_sha256': digest(raw), 'tops': records}


def boolean_cases():
    records = []
    for m, T in ((2, 2), (3, 1)):
        for cap in range(m + 1):
            s, obs = e.layout(m, T, cap), [[0, 0], [T, m - 1]]
            cnf = list(e.clauses(s, obs))
            good, total = [], 0
            for pmask in range(1 << (m * m)):
                matrix = [[bool(pmask & 1 << (i * m + j)) for j in range(m)] for i in range(m)]
                perm_ok = all(sum(row) == 1 for row in matrix) and all(sum(matrix[i][j] for i in range(m)) == 1 for j in range(m))
                F = [row.index(True) for row in matrix] if perm_ok else None
                for cmask in range(1 << ((T + 1) * m)):
                    val = [False] * (s['variables'] + 1)
                    for i in range(m * m):
                        val[i + 1] = bool(pmask & (1 << i))
                    for i in range((T + 1) * m):
                        val[1 + m * m + i] = bool(cmask & (1 << i))
                    e.fill_aux(s, val)
                    bit = lambda t, b: bool(cmask & (1 << (t * m + b)))
                    expected = (perm_ok and sum(bit(0, b) for b in range(m)) <= cap and
                                all(bit(t, b) for t, b in obs) and
                                all(bit(t + 1, b) == bit(t, F[b]) for t in range(T) for b in range(m)))
                    yes = all(any(val[abs(v)] == (v > 0) for v in row) for row in cnf)
                    assert yes == expected
                    if yes:
                        good.append([pmask, cmask])
                    total += 1
            records.append({'m': m, 'T': T, 'cap': cap, 'primary_assignments': total, 'satisfying': len(good),
                            'satisfying_sha256': digest(good), 'cnf': e.stream_summary(s, obs)})
    return records


def propagate(cnf, given):
    pending = [set(row) for row in cnf] + [{v if yes else -v} for v, yes in given.items()]
    fixed = {}
    queue = [next(iter(row)) for row in pending if len(row) == 1]
    while queue:
        literal = queue.pop()
        var, truth = abs(literal), literal > 0
        if var in fixed:
            if fixed[var] != truth:
                return False, fixed
            continue
        fixed[var] = truth
        remaining = []
        for row in pending:
            if literal in row:
                continue
            reduced = row - {-literal}
            if not reduced:
                return False, fixed
            if len(reduced) == 1:
                queue.append(next(iter(reduced)))
            remaining.append(reduced)
        pending = remaining
    return True, fixed


def gate_and_counter_checks():
    table = []
    for a, x, b, y in itertools.product((False, True), repeat=4):
        clauses = ((not a, y), (not x, not b, y), (not y, a, x), (not y, a, b))
        yes = all(any(row) for row in clauses)
        assert yes == (y == (a or (x and b)))
        table.append(yes)
    records = []
    for m in (2, 3):
        for cap in range(m + 1):
            s = e.layout(m, 1, cap)
            cnf = list(e.counter_clauses(s))
            for mask in range(1 << m):
                given = {e.C(s, 0, b): bool(mask & 1 << b) for b in range(m)}
                yes, fixed = propagate(cnf[:-1], given)
                assert yes and all(e.D(s, i, k) in fixed for i in range(m + 1) for k in range(cap + 2))
                assert all(fixed[e.D(s, i, k)] == (sum(given[e.C(s, 0, b)] for b in range(i)) >= k)
                           for i in range(m + 1) for k in range(cap + 2))
                accepted, _ = propagate(cnf, given)
                assert accepted == (mask.bit_count() <= cap)
                records.append({'m': m, 'cap': cap, 'mask': mask, 'accepted': accepted,
                                'auxiliary_sha256': digest([fixed[e.D(s, i, k)] for i in range(m + 1) for k in range(cap + 2)])})
    return {'local_truth_rows': table, 'unit_propagation': records}


def negatives():
    s, obs = e.layout(2, 2, 2), [[0, 0], [2, 1]]
    cnf = list(e.clauses(s, obs))
    good = e.assignment(s, [0, 1], [0, 1])
    assert all(any(good[abs(v)] == (v > 0) for v in row) for row in cnf)
    records = []
    for name, var in (('invalid_permutation', e.P(s, 0, 0)), ('invalid_recurrence', e.C(s, 1, 0)), ('invalid_counter', e.D(s, 1, 1))):
        bad = list(good)
        bad[var] = not bad[var]
        assert not all(any(bad[abs(v)] == (v > 0) for v in row) for row in cnf)
        records.append({'kind': name, 'assignment_sha256': digest(bad)})
    empty = e.assignment(s, [0, 1], [])
    assert all(any(empty[abs(v)] == (v > 0) for v in row) for row in cnf[:-2])
    assert not all(any(empty[abs(v)] == (v > 0) for v in row) for row in cnf)
    records.append({'kind': 'missing_occurrence', 'assignment_sha256': digest(empty)})
    can = e.canonical({'top': 0, 'labels': [1, 2], 'F': [0, 1], 'A': []})
    support, _ = e.physical_support({'fixture': [1, 2]}, can['initial'], can['R'])
    assert not set(support) <= set(can['selectors'])
    records.append({'kind': 'wrong_physical_key', 'key_sha256': digest(can)})
    return records


def full_case(i, p):
    key = e.conjugate(p['initial'], p['R'], p['selectors'])
    assert key == check.conjugate(p['initial'], p['R'], p['selectors'])
    info, train = e.tokens(p['raw'], key['top'], 83), e.tokens(e.prefix(p['raw']), key['top'], 83)
    assert set(e.required(info, key['F'])) <= set(key['A']) and set(e.required(train, key['F'])) <= set(key['A'])
    can = e.canonical(key)
    support, codes = e.physical_support(p['raw'], can['initial'], can['R'])
    assert set(support) <= set(can['selectors'])
    assert {name: e.encode(row, can['initial'], can['R']) for name, row in codes.items()} == p['raw']
    assert {name: e.encode(row, p['initial'], p['R']) for name, row in p['codes'].items()} == p['raw']
    s = e.layout(82, train['T'], 26)
    val = e.assignment(s, key['F'], key['A'])
    assert all(sum(val[e.C(s, t, b)] for b in range(82)) == 26 for t in range(train['T'] + 1))
    cnf = e.stream_summary(s, train['observations'], val)
    assert cnf['violated_clauses'] == 0
    return {'index': i, 'plant_sha256': digest(p), 'physical_key_sha256': digest({k: p[k] for k in ('initial', 'R', 'selectors')}),
            'membership_key': key, 'membership_key_sha256': digest(key), 'canonical_key_sha256': digest(can),
            'canonical_codes_sha256': digest(codes), 'full_token_sha256': digest(info), 'prefix_token_sha256': digest(train),
            'raw_coverage': len({c for row in p['raw'].values() for c in row}),
            'full_required_active': len(e.required(info, key['F'])), 'prefix_required_active': len(e.required(train, key['F'])),
            'prefix_cnf': cnf}


def renamed_case(i, p):
    mapping = random.Random(e.seed('rename', i)).sample(range(83), 83)
    original = e.conjugate(p['initial'], p['R'], p['selectors'])
    labels = sorted(mapping[b] for b in original['labels'])
    F, A = [], []
    for b in labels:
        old_b = original['labels'].index(mapping.index(b))
        F.append(labels.index(mapping[original['labels'][original['F'][old_b]]]))
    A = sorted(labels.index(mapping[original['labels'][a]]) for a in original['A'])
    key = {'top': mapping[original['top']], 'labels': labels, 'F': F, 'A': A}
    initial = [mapping[b] for b in p['initial']]
    assert key == e.conjugate(initial, p['R'], p['selectors'])
    raw = {name: [mapping[c] for c in row] for name, row in p['raw'].items()}
    info = e.tokens(raw, key['top'], 83)
    before = e.tokens(p['raw'], original['top'], 83)
    assert info['rows'] == {name: [mapping[b] for b in row] for name, row in before['rows'].items()}
    assert set(e.required(info, F)) <= set(A)
    can = e.canonical(key)
    support, codes = e.physical_support(raw, can['initial'], can['R'])
    assert set(support) <= set(can['selectors'])
    assert {name: e.encode(row, can['initial'], can['R']) for name, row in codes.items()} == raw
    return {'index': i, 'mapping_sha256': digest(mapping), 'raw_sha256': digest(raw),
            'key_sha256': digest(key), 'canonical_key_sha256': digest(can), 'token_sha256': digest(info)}


def main():
    output = ROOT / 'results/reserve_permutation.json'
    assert not output.exists(), 'Preserve original N49 validation'
    report = {'schema': 'eyes-reserve-permutation-validation-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'hashes': check.code_hashes(), 'analysis_symbols_loaded': 1036, 'training_cells': 688, 'suffix_cells': 348,
              'target_fits': 0, 'control_fits': 0, 'native_solver_calls': 0, 'target_cnf_builds': 0,
              'target_key': None, 'target_key_sha256': None, 'tiny': [], 'boolean_cases': [], 'counter_checks': None,
              'negative_fixtures': [], 'key_exposure': [], 'full_plants': [], 'renamings': [], 'control_hashes': [], 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    data = e.tiny_inputs()
    assert data == check.tiny_inputs()
    for i, raw in enumerate(data):
        report['tiny'].append(tiny_case(i, raw))
        save()
    report['boolean_cases'] = boolean_cases()
    report['counter_checks'] = gate_and_counter_checks()
    report['negative_fixtures'] = negatives()
    save()
    plants = [e.sample('positive', i) for i in range(16)]
    assert plants == [check.sample('positive', i) for i in range(16)]
    existing, seen = check.prior_keys(), set()
    for i, p in enumerate(plants):
        pair = digest({'initial': p['initial'], 'selectors': p['selectors']})
        report['key_exposure'].append({'index': i, 'pair_sha256': pair, 'prior_matches': existing.get(pair, []), 'duplicate_new': pair in seen})
        seen.add(pair)
    save()
    assert all(not r['prior_matches'] and not r['duplicate_new'] for r in report['key_exposure']), 'Exposed key forbids validation admission; preserve record'
    for i, p in enumerate(plants):
        result = full_case(i, p)
        report['full_plants'].append(result)
        save()
        print('N49 supplied-key/CNF stream validated', i, result['prefix_cnf']['clauses'], 'clauses', flush=True)
    report['renamings'] = [renamed_case(i, plants[0]) for i in range(16)]
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in e.NAMES) == e.LENGTHS and sum(e.LENGTHS) == 1036
    assert sum(map(len, e.prefix(corpus).values())) == 688
    controls = e.raw_controls(corpus)
    assert controls == check.old.raw_controls(corpus)
    report['control_hashes'] = [digest(raw) for raw in controls]
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('N49 validation finished; ZERO target/native searches')
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
