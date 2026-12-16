"""N49 independent inverse tokens, position mechanics and Boolean encoding."""
import hashlib
import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.token_union import check as old

digest, sha, prefix, NAMES, LENGTHS = old.digest, old.sha, old.prefix, old.NAMES, old.LENGTHS


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N49|2026102849|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def physical(codes, initial, R):
    n = len(initial)
    assert sorted(R) == list(range(n)) and R[0] == 0
    positions, raw = [initial.index(c) for c in range(n)], []
    for h in codes:
        assert 0 < h < n
        selected, top = positions.index(h), positions.index(0)
        positions[selected], positions[top] = 0, h
        raw.append(selected)
        positions = [R[p] for p in positions]
    return raw


def physical_support(raw, initial, R):
    found, codes = set(), {}
    for name, row in raw.items():
        positions, decoded = [initial.index(c) for c in range(len(initial))], []
        for card in row:
            h, top = positions[card], positions.index(0)
            if not h:
                return None, None
            found.add(h)
            decoded.append(h)
            positions[card], positions[top] = 0, h
            positions = [R[p] for p in positions]
        codes[name] = decoded
    return sorted(found), codes


def tokens(raw, H, n):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'status': 'REJECTED_TOP_ZERO', 'top': H, 'witness': [name, 0, H]}
    labels = [c for c in range(n) if c != H]
    rows, observations = {}, []
    for name, values in raw.items():
        carrier, top, row = {c: c for c in labels}, H, []
        for t, card in enumerate(values):
            assert card != top
            token = next(b for b, c in carrier.items() if c == card)
            carrier[token], top = top, card
            row.append(token)
            observations.append([t, labels.index(token)])
        rows[name] = row
    return {'status': 'TOKENS', 'top': H, 'labels': labels, 'rows': rows, 'observations': observations,
            'T': max(len(v) for v in raw.values()) - 1}


def required(info, F):
    found = set()
    for t, b in info['observations']:
        for _ in range(t):
            b = F[b]
        found.add(b)
    return sorted(found)


def conjugate(initial, R, selectors):
    labels = sorted(initial[1:])
    by_position = {p: labels.index(initial[p]) for p in range(1, len(initial))}
    F = [by_position[R[initial.index(b)]] for b in labels]
    A = sorted(by_position[p] for p in selectors)
    return {'top': initial[0], 'labels': labels, 'F': F, 'A': A}


def canonical(key):
    labels = key['labels']
    assert sorted(key['F']) == list(range(len(labels))) and key['A'] == sorted(set(key['A']))
    return {'initial': [key['top']] + labels,
            'R': [0] + [1 + key['F'][i] for i in range(len(labels))], 'selectors': [1 + i for i in key['A']]}


def layout(m, T, cap):
    base = m * m + (T + 1) * m
    return {'m': m, 'T': T, 'cap': cap, 'counter_start': base,
            'variables': base + (m + 1) * (cap + 2),
            'fixed_clauses': 2 * m + m * m * (m - 1) + 2 * T * m * m,
            'counter_clauses': (m + 1) + (cap + 1) + 4 * m * (cap + 1) + 1}


def ids(s):
    m, T, cap = s['m'], s['T'], s['cap']
    p = [[1 + b * m + j for j in range(m)] for b in range(m)]
    c = [[1 + m * m + t * m + b for b in range(m)] for t in range(T + 1)]
    d = [[1 + s['counter_start'] + i * (cap + 2) + k for k in range(cap + 2)] for i in range(m + 1)]
    return p, c, d


def counter_clauses(s):
    _, c, d = ids(s)
    for row in d:
        yield [row[0]]
    for v in d[0][1:]:
        yield [-v]
    for i in range(1, len(d)):
        for k in range(1, len(d[0])):
            y, a, x, b = d[i][k], d[i - 1][k], c[0][i - 1], d[i - 1][k - 1]
            yield [-a, y]
            yield [-x, -b, y]
            yield [-y, a, x]
            yield [-y, a, b]
    yield [-d[-1][-1]]


def clauses(s, observations):
    p, c, _ = ids(s)
    for row in list(p) + [list(v) for v in zip(*p)]:
        yield row
        for a, b in itertools.combinations(row, 2):
            yield [-a, -b]
    for t in range(s['T']):
        for b, row in enumerate(p):
            for j, edge in enumerate(row):
                yield [-edge, -c[t + 1][b], c[t][j]]
                yield [-edge, c[t + 1][b], -c[t][j]]
    yield from counter_clauses(s)
    for t, b in observations:
        yield [c[t][b]]


def fill_aux(s, value):
    _, c, d = ids(s)
    for i, row in enumerate(d):
        count = sum(value[v] for v in c[0][:i])
        for k, var in enumerate(row):
            value[var] = count >= k
    return value


def assignment(s, F, A):
    p, c, _ = ids(s)
    value = [False] * (s['variables'] + 1)
    for b, j in enumerate(F):
        value[p[b][j]] = True
    for t, row in enumerate(c):
        for b, var in enumerate(row):
            current = b
            for _ in range(t):
                current = F[current]
            value[var] = current in A
    return fill_aux(s, value)


def stream_summary(s, observations, value=None):
    expected = s['fixed_clauses'] + s['counter_clauses'] + len(observations)
    line = f'p cnf {s["variables"]} {expected}\n'.encode()
    h, size, literals, count, bad = hashlib.sha256(line), len(line), 0, 0, 0
    for row in clauses(s, observations):
        line = ((' '.join(str(v) for v in row) + ' 0\n') if row else '0\n').encode()
        h.update(line)
        size += len(line)
        literals += len(row)
        count += 1
        if value is not None:
            bad += not any((v > 0 and value[v]) or (v < 0 and not value[-v]) for v in row)
    assert count == expected
    return {'variables': s['variables'], 'clauses': count, 'literals': literals, 'bytes': size,
            'sha256': h.hexdigest(), 'violated_clauses': bad if value is not None else None}


def sample(role, i, n=83, cap=26, sizes=None, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    initial = rng.sample(range(n), n)
    R = [0] + rng.sample(range(1, n), n - 1)
    active = rng.sample(range(1, n), cap)
    sizes = sizes if sizes is not None else dict(zip(NAMES, LENGTHS))
    codes = {name: [rng.choice(active) for _ in range(length)] for name, length in sizes.items()}
    raw = {name: physical(row, initial, R) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'R': R, 'selectors': active, 'codes': codes, 'raw': raw}


def tiny_inputs():
    rng, values = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            raw = sample('tiny', i, 5, 2, {str(j): 12 for j in range(3)}, rng)['raw']
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        values.append(raw)
    return values


def prior_keys():
    value = old.prior_keys()
    for folder in ('token_union', 'reserve_stride_classes', 'orbit_completion', 'static_reserve_point'):
        report = json.loads((ROOT / f'results/{folder}_preflight.json').read_text())
        for p in report['gates']['positives']:
            key = p.get('pair_sha256', p.get('key_sha256'))
            if folder == 'static_reserve_point':
                key = report['gates']['key_exposure'][p['index']]['pair_sha256']
            value.setdefault(key, []).append([folder, p['index']])
    return value


def code_hashes():
    here = ROOT / 'experiments/reserve_permutation'
    paths = list(here.glob('*.py')) + [here / 'PROTOCOL.md', here / 'DERIVATION.md', ROOT / 'data/corpus.json', ROOT / 'data/relations.json']
    paths += [ROOT / 'experiments/token_union' / name for name in ('inputs.py', 'check.py')]
    paths += [ROOT / 'experiments/conditional_gap' / name for name in ('check.py', 'contexts.json', 'resources/analytical_overview.txt')]
    paths += [ROOT / 'results' / name for name in ('conditional_gap.json', 'joint_reserve_language.json', 'reserve_assignment.json',
              'unknown_top.json', 'token_union_preflight.json', 'reserve_stride_classes_preflight.json', 'orbit_completion_preflight.json',
              'static_reserve_point_preflight.json', 'static_reserve_point.json', 'static_reserve_point_audit.json')]
    return {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in sorted(set(paths))}


def tiny_case(i, raw):
    records = []
    for H in range(5):
        labels = [c for c in range(5) if c != H]
        physical_hist = Counter()
        for reserve in itertools.permutations(labels):
            initial = [H] + list(reserve)
            for images in itertools.permutations(range(1, 5)):
                support, _ = physical_support(raw, initial, [0] + list(images))
                physical_hist['ZERO' if support is None else str(len(support))] += 1
        info = tokens(raw, H, 5)
        if info['status'] == 'REJECTED_TOP_ZERO':
            assert physical_hist == {'ZERO': 576}
            records.append({'top': H, 'status': info['status'], 'physical_histogram': dict(physical_hist),
                            'membership_histogram': {'ZERO': 24}, 'physical_keys': 576, 'F_keys': 0,
                            'A_assignments': 0, 'satisfying_assignments': 0, 'token_sha256': digest(info)})
            continue
        s = layout(4, info['T'], 2)
        cnf = list(clauses(s, info['observations']))
        histogram, required_rows, satisfied = Counter(), [], 0
        for F_tuple in itertools.permutations(range(4)):
            F = list(F_tuple)
            needed = required(info, F)
            histogram[str(len(needed))] += 1
            key = {'top': H, 'labels': labels, 'F': F, 'A': needed}
            can = canonical(key)
            support, codes = physical_support(raw, can['initial'], can['R'])
            assert support == can['selectors']
            assert {name: physical(row, can['initial'], can['R']) for name, row in codes.items()} == raw
            required_rows.append([F, needed, digest(codes)])
            for mask in range(16):
                A = [b for b in range(4) if mask & (1 << b)]
                value = assignment(s, F, A)
                yes = all(any(value[abs(v)] == (v > 0) for v in row) for row in cnf)
                assert yes == (len(A) <= 2 and set(needed) <= set(A))
                satisfied += yes
        assert dict(physical_hist) == {k: 24 * v for k, v in histogram.items()}
        records.append({'top': H, 'status': 'EQUIVALENT', 'physical_histogram': dict(physical_hist),
                        'membership_histogram': dict(histogram), 'physical_keys': 576, 'F_keys': 24,
                        'A_assignments': 384, 'satisfying_assignments': satisfied, 'token_sha256': digest(info),
                        'required_sha256': digest(required_rows), 'cnf': stream_summary(s, info['observations'])})
    return {'index': i, 'raw_sha256': digest(raw), 'tops': records}


def boolean_semantics(s, pmask, cmask, observations):
    m = s['m']
    matrix = [[bool(pmask & 1 << (b * m + j)) for j in range(m)] for b in range(m)]
    if not all(sum(row) == 1 for row in matrix) or not all(sum(row) == 1 for row in zip(*matrix)):
        return False
    F = [row.index(True) for row in matrix]
    C = [[bool(cmask & 1 << (t * m + b)) for b in range(m)] for t in range(s['T'] + 1)]
    return (sum(C[0]) <= s['cap'] and all(C[t][b] for t, b in observations) and
            all(C[t + 1][b] == C[t][F[b]] for t in range(s['T']) for b in range(m)))


def boolean_cases():
    cases = []
    for m, T in ((2, 2), (3, 1)):
        for cap in range(m + 1):
            s, obs = layout(m, T, cap), [[0, 0], [T, m - 1]]
            p, c, _ = ids(s)
            primary_vars = [v for row in p + c for v in row]
            cnf = list(clauses(s, obs))
            good, total = [], 0
            for pmask in range(1 << (m * m)):
                for cmask in range(1 << ((T + 1) * m)):
                    value = [False] * (s['variables'] + 1)
                    combined = pmask | (cmask << (m * m))
                    for k, var in enumerate(primary_vars):
                        value[var] = bool(combined & (1 << k))
                    fill_aux(s, value)
                    yes = all(any(value[abs(v)] == (v > 0) for v in row) for row in cnf)
                    assert yes == boolean_semantics(s, pmask, cmask, obs)
                    if yes:
                        good.append([pmask, cmask])
                    total += 1
            cases.append({'m': m, 'T': T, 'cap': cap, 'primary_assignments': total,
                          'satisfying': len(good), 'satisfying_sha256': digest(good), 'cnf': stream_summary(s, obs)})
    assert sum(c['primary_assignments'] for c in cases) == 134144
    return cases


def unit_closure(cnf, given):
    values = dict(given)
    changed = True
    while changed:
        changed = False
        for clause in cnf:
            if any(abs(v) in values and values[abs(v)] == (v > 0) for v in clause):
                continue
            todo = [v for v in clause if abs(v) not in values]
            if not todo:
                return False, values
            if len(todo) == 1:
                values[abs(todo[0])] = todo[0] > 0
                changed = True
    return True, values


def gate_and_counter_checks():
    table = []
    for a, x, b, y in itertools.product((False, True), repeat=4):
        yes = (not a or y) and (not x or not b or y) and (not y or a or x) and (not y or a or b)
        assert yes == (y == (a or (x and b)))
        table.append(yes)
    rows = []
    for m in (2, 3):
        for cap in range(m + 1):
            s = layout(m, 1, cap)
            _, c, d = ids(s)
            cnf = list(counter_clauses(s))
            for mask in range(1 << m):
                given = {var: bool(mask & 1 << b) for b, var in enumerate(c[0])}
                yes, fixed = unit_closure(cnf[:-1], given)
                assert yes and all(v in fixed for row in d for v in row)
                assert all(fixed[var] == (sum(given[v] for v in c[0][:i]) >= k)
                           for i, row in enumerate(d) for k, var in enumerate(row))
                accepted, _ = unit_closure(cnf, given)
                assert accepted == (mask.bit_count() <= cap)
                rows.append({'m': m, 'cap': cap, 'mask': mask, 'accepted': accepted,
                             'auxiliary_sha256': digest([fixed[v] for row in d for v in row])})
    return {'local_truth_rows': table, 'unit_propagation': rows}


def negative_fixtures():
    s, obs = layout(2, 2, 2), [[0, 0], [2, 1]]
    p, c, d = ids(s)
    good = assignment(s, [0, 1], [0, 1])
    cnf = list(clauses(s, obs))
    assert all(any(good[abs(v)] == (v > 0) for v in row) for row in cnf)
    result = []
    for name, var in (('invalid_permutation', p[0][0]), ('invalid_recurrence', c[1][0]), ('invalid_counter', d[1][1])):
        bad = list(good)
        bad[var] = not bad[var]
        assert not all(any(bad[abs(v)] == (v > 0) for v in row) for row in cnf)
        result.append({'kind': name, 'assignment_sha256': digest(bad)})
    empty = assignment(s, [0, 1], [])
    assert all(any(empty[abs(v)] == (v > 0) for v in row) for row in cnf[:-2])
    assert not all(any(empty[abs(v)] == (v > 0) for v in row) for row in cnf)
    result.append({'kind': 'missing_occurrence', 'assignment_sha256': digest(empty)})
    key = {'top': 0, 'labels': [1, 2], 'F': [0, 1], 'A': []}
    can = canonical(key)
    support, _ = physical_support({'fixture': [1, 2]}, can['initial'], can['R'])
    assert not set(support) <= set(can['selectors'])
    result.append({'kind': 'wrong_physical_key', 'key_sha256': digest(can)})
    return result


def full_case(i, p):
    key = conjugate(p['initial'], p['R'], p['selectors'])
    info = tokens(p['raw'], key['top'], 83)
    train_info = tokens(prefix(p['raw']), key['top'], 83)
    assert set(required(info, key['F'])) <= set(key['A'])
    assert set(required(train_info, key['F'])) <= set(key['A'])
    can = canonical(key)
    support, codes = physical_support(p['raw'], can['initial'], can['R'])
    assert set(support) <= set(can['selectors'])
    assert {name: physical(row, can['initial'], can['R']) for name, row in codes.items()} == p['raw']
    assert {name: physical(row, p['initial'], p['R']) for name, row in p['codes'].items()} == p['raw']
    s = layout(82, train_info['T'], 26)
    values = assignment(s, key['F'], key['A'])
    _, c, _ = ids(s)
    assert all(sum(values[v] for v in row) == 26 for row in c)
    cnf = stream_summary(s, train_info['observations'], values)
    assert cnf['violated_clauses'] == 0
    return {'index': i, 'plant_sha256': digest(p), 'physical_key_sha256': digest({k: p[k] for k in ('initial', 'R', 'selectors')}),
            'membership_key': key, 'membership_key_sha256': digest(key), 'canonical_key_sha256': digest(can),
            'canonical_codes_sha256': digest(codes), 'full_token_sha256': digest(info), 'prefix_token_sha256': digest(train_info),
            'raw_coverage': len({c for row in p['raw'].values() for c in row}),
            'full_required_active': len(required(info, key['F'])), 'prefix_required_active': len(required(train_info, key['F'])),
            'prefix_cnf': cnf}


def renamed_case(i, p):
    mapping = random.Random(seed('rename', i)).sample(range(83), 83)
    renamed = {**p, 'initial': [mapping[c] for c in p['initial']],
               'raw': {name: [mapping[c] for c in row] for name, row in p['raw'].items()}}
    original = conjugate(p['initial'], p['R'], p['selectors'])
    key = conjugate(renamed['initial'], p['R'], p['selectors'])
    old_labels, labels = original['labels'], key['labels']
    assert key['F'] == [labels.index(mapping[old_labels[original['F'][old_labels.index(mapping.index(c))]]]) for c in labels]
    assert set(labels[b] for b in key['A']) == {mapping[old_labels[b]] for b in original['A']}
    info = tokens(renamed['raw'], key['top'], 83)
    before = tokens(p['raw'], original['top'], 83)
    assert info['rows'] == {name: [mapping[b] for b in row] for name, row in before['rows'].items()}
    assert set(required(info, key['F'])) <= set(key['A'])
    can = canonical(key)
    support, codes = physical_support(renamed['raw'], can['initial'], can['R'])
    assert set(support) <= set(can['selectors'])
    assert {name: physical(row, can['initial'], can['R']) for name, row in codes.items()} == renamed['raw']
    return {'index': i, 'mapping_sha256': digest(mapping), 'raw_sha256': digest(renamed['raw']),
            'key_sha256': digest(key), 'canonical_key_sha256': digest(can), 'token_sha256': digest(info)}


def main():
    path = ROOT / 'results/reserve_permutation.json'
    output = ROOT / 'results/reserve_permutation_audit.json'
    assert not output.exists(), 'Preserve original N49 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-reserve-permutation-validation-v1' and report['run_status'] == 'finished;independent audit pending'
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['target_fits'] == report['control_fits'] == report['native_solver_calls'] == report['target_cnf_builds'] == 0
    assert report['target_key'] is None and report['target_key_sha256'] is None
    data = tiny_inputs()
    assert len(report['tiny']) == 64
    for i, raw in enumerate(data):
        assert report['tiny'][i] == tiny_case(i, raw)
    assert report['boolean_cases'] == boolean_cases()
    assert report['counter_checks'] == gate_and_counter_checks()
    assert report['negative_fixtures'] == negative_fixtures()
    existing, seen, exposures = prior_keys(), set(), []
    plants = [sample('positive', i) for i in range(16)]
    for i, p in enumerate(plants):
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposures.append({'index': i, 'pair_sha256': key, 'prior_matches': existing.get(key, []), 'duplicate_new': key in seen})
        seen.add(key)
    assert report['key_exposure'] == exposures
    assert all(not r['prior_matches'] and not r['duplicate_new'] for r in exposures)
    assert len(report['full_plants']) == 16
    for i, p in enumerate(plants):
        assert report['full_plants'][i] == full_case(i, p)
        print('Independent N49 full supplied-key/CNF check passed', i, flush=True)
    assert report['renamings'] == [renamed_case(i, plants[0]) for i in range(16)]
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == report['analysis_symbols_loaded'] == 1036
    assert sum(map(len, prefix(corpus).values())) == report['training_cells'] == 688
    assert report['suffix_cells'] == 348
    assert report['control_hashes'] == [digest(raw) for raw in old.raw_controls(corpus)]
    audit = {'schema': 'eyes-reserve-permutation-validation-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'tiny_cases': 64,
             'physical_geometry_keys': sum(t['physical_keys'] for e in report['tiny'] for t in e['tops']),
             'F_keys': sum(t['F_keys'] for e in report['tiny'] for t in e['tops']),
             'tiny_A_assignments': sum(t['A_assignments'] for e in report['tiny'] for t in e['tops']),
             'boolean_primary_assignments': sum(e['primary_assignments'] for e in report['boolean_cases']),
             'counter_input_cases': len(report['counter_checks']['unit_propagation']), 'full_supplied_keys': 16,
             'full_prefix_cnf_clauses': sum(p['prefix_cnf']['clauses'] for p in report['full_plants']),
             'renamings': 16, 'target_fits': 0, 'native_solver_calls': 0,
             'scope': 'Exactmodel/encoding/suppliedkeyvalidationONLY;notrecovery/nativebudgetvalidation/Noitacompatibility/exclusion/meaning.'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N49 exhaustive equivalence/Boolean/auxiliary/supplied-key/source audit')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
