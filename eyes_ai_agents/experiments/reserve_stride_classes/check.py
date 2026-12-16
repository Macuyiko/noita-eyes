"""N46 independent position-table mechanics, inverse tokens and proof audit."""
import hashlib
import itertools
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.token_union import check as old

digest, sha, prefix = old.digest, old.sha, old.prefix
NAMES, LENGTHS = old.NAMES, old.LENGTHS


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N46|2026102846|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def physical(codes, initial, stride):
    m = len(initial) - 1
    positions, raw = [initial.index(c) for c in range(m + 1)], []
    for h in codes:
        assert 0 < h <= m
        chosen, top = positions.index(h), positions.index(0)
        positions[chosen], positions[top] = 0, h
        raw.append(chosen)
        positions = [0 if p == 0 else 1 + (p - 1 + stride) % m for p in positions]
    return raw


def patterns(raw, H, n=83, size=8, stride=2):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO', 'witness': {'panel': name, 'position': 0, 'card': H}}
    tokens = [c for c in range(n) if c != H]
    observations = {c: [] for c in tokens}
    for name, row in raw.items():
        attached, top = {c: c for c in tokens}, H
        clock = 0
        for t, card in enumerate(row):
            assert card != top
            token = next(b for b, carrier in attached.items() if carrier == card)
            observations[token].append({'panel': name, 'position': t, 'residue': clock})
            attached[token], top = top, card
            clock = (clock + stride) % (n - 1)
    rows = [{'token': c, 'residues': sorted({e['residue'] for e in observations[c]}),
             'count': len(observations[c]), 'occurrences': observations[c]} for c in tokens]
    rows = sorted(rows, key=lambda r: (-len(r['residues']), -r['count'], r['token']))
    return {'top': H, 'status': 'PATTERNS', 'selected': rows[:min(size, n - 1)], 'all_patterns_sha256': digest(rows)}


def coverage(raw, stride, n=83, cap=26):
    orbit, p = set(), 0
    while p not in orbit:
        orbit.add(p)
        p = (p + stride) % (n - 1)
    first = {}
    for name, row in raw.items():
        for t, c in enumerate(row):
            first.setdefault(c, {'panel': name, 'position': t, 'card': c})
    bound = 1 + cap * len(orbit)
    return {'stride': stride, 'n': n, 'cap': cap, 'orbit_length': len(orbit), 'bound': bound,
            'distinct_labels': len(first), 'witness': list(first.values())[:bound + 1],
            'status': 'EXCLUDED_ORBIT_COVERAGE' if len(first) > bound else 'UNKNOWN_COVERAGE_ONLY'}


def classes():
    units = [u for u in range(82) if len({u * p % 82 for p in range(82)}) == 82]
    rows = []
    for s in range(82):
        reachable = {u * s % 82 for u in units}
        rep = next(r for r in (0, 1, 2, 41) if r in reachable)
        rows.append({'stride': s, 'representative': rep, 'unit': min(u for u in units if u * s % 82 == rep)})
    assert Counter(r['representative'] for r in rows) == {0: 1, 1: 40, 2: 40, 41: 1}
    for row in rows:
        s, r, u = (row[k] for k in ('stride', 'representative', 'unit'))
        f = [0] + [1 + u * p % 82 for p in range(82)]
        for p in range(83):
            R = 0 if p == 0 else 1 + (p - 1 + s) % 82
            imageR = 0 if f[p] == 0 else 1 + (f[p] - 1 + r) % 82
            assert f[R] == imageR
            for h in range(1, 83):
                swapped = h if p == 0 else 0 if p == h else p
                swapped_image = f[h] if f[p] == 0 else 0 if f[p] == f[h] else f[p]
                assert f[swapped] == swapped_image
    return rows


def sample(role, i, n=83, stride=2, cap=26, sizes=None, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    initial = rng.sample(range(n), n)
    if stride is None:
        stride = rng.randrange(n - 1)
    active = rng.sample(range(1, n), cap)
    sizes = sizes if sizes is not None else dict(zip(NAMES, LENGTHS))
    codes = {name: [rng.choice(active) for _ in range(length)] for name, length in sizes.items()}
    raw = {name: physical(row, initial, stride) for name, row in codes.items()}
    return {'index': i, 'stride': stride, 'initial': initial, 'selectors': active, 'codes': codes, 'raw': raw}


def validate_true(p):
    initial, active, s = (p[k] for k in ('initial', 'selectors', 'stride'))
    n = len(initial)
    expected = patterns(p['raw'], initial[0], n, n - 1, s)
    assert expected['status'] == 'PATTERNS'
    union = set()
    for row in expected['selected']:
        q = initial.index(row['token']) - 1
        for event in row['occurrences']:
            h = 1 + (q + event['residue']) % (n - 1)
            assert h == p['codes'][event['panel']][event['position']] and h in active
            union.add(h)
    assert union <= set(active)
    bound = coverage(p['raw'], s, n, len(active))
    assert bound['distinct_labels'] <= bound['bound']


def tiny_inputs():
    rng, data = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            raw = sample('tiny', i, 5, 2, 2, {str(j): 12 for j in range(3)}, rng)['raw']
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        data.append(raw)
    return data


def prior_keys():
    result = old.prior_keys()
    for p in json.loads((ROOT / 'results/token_union_preflight.json').read_text())['gates']['positives']:
        result.setdefault(p['key_sha256'], []).append(['token_union', p['index']])
    return result


def audit_screen(raw, screen):
    n, cap, size, limit, stride = (screen[k] for k in ('n', 'cap', 'subset_size', 'limit_per_top', 'stride'))
    assert stride == 2 and len(screen['entries']) == screen['visited_tops'] == n
    total = 0
    for H, entry in enumerate(screen['entries']):
        expected = patterns(raw, H, n, size, stride)
        if expected['status'] == 'REJECTED_TOP_ZERO':
            assert entry == expected
        else:
            assert entry['top'] == H and entry['selected'] == expected['selected']
            assert entry['all_patterns_sha256'] == expected['all_patterns_sha256']
            search = entry['search']
            assert (search['m'], search['cap'], search['limit']) == (n - 1, cap, limit)
            assert entry['status'] == search['status']
            total += old.audit_search(expected['selected'], search)
    excluded = all(e['status'] in ('UNSAT_SUBSET', 'REJECTED_TOP_ZERO') for e in screen['entries'])
    assert screen['status'] == ('EXCLUDED_FROZEN_PREFIX_MODEL' if excluded else 'UNKNOWN_FULL_MODEL')
    assert screen['tests'] == total
    return total


def code_hashes():
    here = ROOT / 'experiments/reserve_stride_classes'
    paths = list(here.glob('*.py')) + [here / 'PROTOCOL.md']
    paths += list((ROOT / 'experiments/token_union').glob('*.py'))
    paths += [ROOT / 'experiments/token_union/PROTOCOL.md', ROOT / 'data/corpus.json', ROOT / 'data/relations.json',
              ROOT / 'experiments/conditional_gap/check.py', ROOT / 'experiments/conditional_gap/contexts.json',
              ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt']
    paths += [ROOT / 'results' / name for name in ('token_union.json', 'token_union_audit.json', 'token_union_preflight.json',
              'joint_reserve_language.json', 'joint_reserve_language_audit.json', 'conditional_gap.json',
              'reserve_assignment.json', 'unknown_top.json')]
    return {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in sorted(set(paths))}


def tiny_oracle(raw, H, rows):
    """Exhaustive physical decoder, independent of token constraint evaluation."""
    labels = [r['token'] for r in rows]
    n = len(labels) + 1
    found = False
    for reserve in itertools.permutations(labels):
        if reserve[0] != labels[0]:
            continue
        active = set()
        for values in raw.values():
            positions = [([H] + list(reserve)).index(c) for c in range(n)]
            for c in values:
                h, top = positions[c], positions.index(0)
                if h == 0:
                    active.add(-1)
                    break
                active.add(h)
                positions[c], positions[top] = 0, h
                positions = [0 if p == 0 else 1 + (p + 1) % (n - 1) for p in positions]
        found |= -1 not in active and len(active) <= 2
    assert found == old.oracle(rows, n - 1, 2)
    return found


def conjugacy_fixture(i):
    n = 5 if i % 2 == 0 else 7
    p = sample('conjugacy', i, n, None, 3, {'0': 25, '1': 25})
    validate_true(p)
    outputs = []
    for u in range(n - 1):
        if math.gcd(u, n - 1) != 1:
            continue
        f = [0] + [1 + u * j % (n - 1) for j in range(n - 1)]
        initial = [p['initial'][f.index(j)] for j in range(n)]
        codes = {name: [f[h] for h in row] for name, row in p['codes'].items()}
        s = u * p['stride'] % (n - 1)
        raw = {name: physical(row, initial, s) for name, row in codes.items()}
        assert raw == p['raw']
        outputs.append({'unit': u, 'stride': s, 'initial_sha256': digest(initial), 'codes_sha256': digest(codes),
                        'raw_sha256': digest(raw)})
    return {'index': i, 'plant_sha256': digest(p), 'transforms': outputs,
            'coverage': coverage(p['raw'], p['stride'], n, 3)}


def boundary_fixture(s):
    codes = list(range(1, 27)) + [1] if s == 0 else [h for h in range(1, 27) for _ in range(2)] + [1]
    raw = physical(codes, list(range(83)), s)
    required = 27 if s == 0 else 53
    assert len(set(raw)) == required
    absent = min(set(range(83)) - set(raw))
    good = coverage({'fixture': raw}, s)
    bad = coverage({'fixture': raw + [absent]}, s)
    assert good['status'] == 'UNKNOWN_COVERAGE_ONLY' and bad['status'] == 'EXCLUDED_ORBIT_COVERAGE'
    return {'stride': s, 'raw': raw, 'appended_card': absent, 'boundary': good, 'over_boundary': bad}


def audit_preflight(report):
    assert report['schema'] == 'eyes-reserve-stride-preflight-v1'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    g = report['gates']
    assert g['classes'] == classes()
    assert len(g['conjugacy']) == len(g['orbit']) == 64
    for i, entry in enumerate(g['conjugacy']):
        assert entry == conjugacy_fixture(i)
    for i, entry in enumerate(g['orbit']):
        p = sample('orbit', i, stride=(0, 1, 2, 41)[i % 4])
        validate_true(p)
        assert entry == {'index': i, 'plant_sha256': digest(p), 'coverage': coverage(p['raw'], p['stride'])}
    assert g['boundaries'] == [boundary_fixture(s) for s in (0, 41)]
    data = tiny_inputs()
    assert len(g['tiny']) == 64
    for i, (raw, entry) in enumerate(zip(data, g['tiny'])):
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        assert (entry['screen']['n'], entry['screen']['cap'], entry['screen']['subset_size'], entry['screen']['limit_per_top']) == (5, 2, 4, 500000)
        audit_screen(raw, entry['screen'])
        oracle = []
        for b in entry['screen']['entries']:
            if b['status'] == 'REJECTED_TOP_ZERO':
                oracle.append(None)
            else:
                feasible = tiny_oracle(raw, b['top'], b['selected'])
                oracle.append(feasible)
                assert b['status'] == ('SAT_SUBSET' if feasible else 'UNSAT_SUBSET')
        assert entry['oracle'] == oracle
    seen, prior, failures = set(), prior_keys(), []
    assert len(g['positives']) == 16
    for i, entry in enumerate(g['positives']):
        p = sample('positive', i)
        validate_true(p)
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposed = key in prior or key in seen
        seen.add(key)
        assert entry['index'] == i and entry['plant_sha256'] == digest(p) and entry['key_sha256'] == key
        assert entry['prior_key_matches'] == prior.get(key, []) and entry['exposed_or_duplicate'] == exposed
        assert entry['raw_coverage'] == len({c for row in p['raw'].values() for c in row})
        expected = patterns(prefix(p['raw']), p['initial'][0])
        assert entry['patterns'] == expected
        result = entry['search']
        assert (result['m'], result['cap'], result['limit']) == (82, 26, 500000)
        old.audit_search(expected['selected'], result)
        if exposed or result['status'] != 'SAT_SUBSET':
            failures.append(i)
    assert g['positive_failures'] == failures and g['capability_gate_passed'] == (not failures)
    original = json.loads((ROOT / 'results/token_union_preflight.json').read_text())
    rows = original['gates']['unit_rows']
    assert g['budgets'] == original['gates']['budgets']
    for stored in g['budgets'].values():
        old.audit_search(rows, stored)
    assert g['corrupt_witness_negatives'] == original['gates']['corrupt_witness_negatives']
    for kind in g['corrupt_witness_negatives']:
        bad = json.loads(json.dumps(g['budgets']['500000']))
        if kind == 'duplicate_position':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            old.witness(rows, bad)
        except AssertionError:
            pass
        else:
            raise AssertionError('corrupt witness accepted')
    assert len(g['wrapper_budget_screens']) == 4
    for limit, screen in zip((0, 1, 7, 8), g['wrapper_budget_screens']):
        assert screen['limit_per_top'] == limit
        audit_screen(data[0], screen)
    assert len(g['transported_renamings']) == 16
    p = sample('positive', 0)
    selected = g['positives'][0]['patterns']['selected']
    original_result = g['positives'][0]['search']
    for i, entry in enumerate(g['transported_renamings']):
        rename = random.Random(seed('rename', i)).sample(range(83), 83)
        raw = {name: [rename[c] for c in row] for name, row in prefix(p['raw']).items()}
        all_rows = patterns(raw, rename[p['initial'][0]], 83, 82)['selected']
        by_token = {r['token']: r for r in all_rows}
        transported = [{**r, 'token': rename[r['token']]} for r in selected]
        assert all(by_token[r['token']] == r for r in transported)
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw) and entry['transported_patterns'] == transported
        old.audit_search(transported, entry['search'])
        for field in ('status', 'counts', 'positions', 'union'):
            assert entry['search'][field] == original_result[field]
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    controls = old.raw_controls(corpus)
    assert g['raw_control_hashes'] == [digest(raw) for raw in controls]
    return {'classes_verified': 82, 'conjugacy_cases': 64, 'full_orbit_cases': 64,
            'coverage_boundaries': 2, 'tiny_cases': 64, 'tiny_tops': 320, 'positive_subsets': 16,
            'positive_failures': failures, 'capability_gate_passed': not failures,
            'budget_and_witness_checks': True, 'transported_renamings': 16, 'controls_regenerated': 16}


def dependency_replay():
    expected = {'token_union.json': 'f74145dcdead24ba3d52a59c253f0a0975ab375ed857cce9318923eec40c08c8',
                'token_union_audit.json': '2dacbea68fd4cbfa52466d9f79423842942aa765fb335c72852328bad631574f',
                'token_union_preflight.json': 'f767c61cbd9aa2eb4e7bba7ed32ec7da76f6981538e374489b64c25c75b9fce0'}
    for name, value in expected.items():
        assert sha(ROOT / 'results' / name) == value
    report = json.loads((ROOT / 'results/token_union.json').read_text())
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    preflight = json.loads((ROOT / 'results/token_union_preflight.json').read_text())
    old.audit_preflight(preflight)
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    screens = [report['target']] + [e['screen'] for e in report['controls']]
    raws = [corpus] + old.raw_controls(corpus)
    assert len(screens) == len(raws) == 17
    total = 0
    for i, (raw, screen) in enumerate(zip(raws, screens)):
        assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_top']) == (83, 26, 8, 500000)
        if i:
            entry = report['controls'][i - 1]
            assert entry['index'] == i - 1 and entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(prefix(raw))
        total += old.audit_screen(prefix(raw), screen)
        print('Reused N45 class1 proof verified', i, flush=True)
    assert total == report['tests'] == 10379264
    return {'hashes': expected, 'screens_verified': 17, 'tests_verified': total,
            'statuses': [s['status'] for s in screens]}


def audit_case(raw, entry, dependency_status):
    assert entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(prefix(raw))
    training = prefix(raw)
    assert entry['coverage'] == [coverage(training, s) for s in (0, 41)]
    for cert in entry['coverage']:
        witnesses = cert['witness']
        assert len({w['card'] for w in witnesses}) == len(witnesses)
        assert all(training[w['panel']][w['position']] == w['card'] for w in witnesses)
        if cert['status'] == 'EXCLUDED_ORBIT_COVERAGE':
            assert len(witnesses) == cert['bound'] + 1
    screen = entry['stride2']
    assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_top']) == (83, 26, 8, 500000)
    tests = audit_screen(training, screen)
    statuses = {'0': entry['coverage'][0]['status'], '1': dependency_status, '2': screen['status'],
                '41': entry['coverage'][1]['status']}
    assert entry['class_statuses'] == statuses
    excluded = all(s.startswith('EXCLUDED_') for s in statuses.values())
    assert entry['status'] == ('EXCLUDED_FIXED_STRIDE_FAMILY' if excluded else 'UNKNOWN_FIXED_STRIDE_FAMILY')
    assert entry['unknown_classes'] == [int(k) for k, v in statuses.items() if not v.startswith('EXCLUDED_')]
    return tests


def main():
    path = ROOT / 'results/reserve_stride_classes.json'
    output = ROOT / 'results/reserve_stride_classes_audit.json'
    assert not output.exists(), 'Preserve original N46 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-reserve-stride-v1' and report['run_status'].startswith('finished;')
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_cells'] == 688
    assert report['target_key'] is None and report['target_key_sha256'] is None
    assert report['language_fits'] == report['plaintext_equalities_used'] == report['suffix_constraint_calculations'] == 0
    assert report['classes'] == classes()
    preflight = json.loads((ROOT / 'results/reserve_stride_classes_preflight.json').read_text())
    gates = audit_preflight(preflight)
    assert report['capability_gate_passed'] == gates['capability_gate_passed']
    audit = {'schema': 'eyes-reserve-stride-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'preflight': gates, 'dependency': None, 'target_status': None, 'control_statuses': [], 'new_tests_verified': 0}
    if not gates['capability_gate_passed']:
        assert report['target'] is None and report['controls'] == [] and report['new_tests'] == report['target_searches'] == 0
        assert report['dependency'] is None
    else:
        dependency = dependency_replay()
        assert report['dependency'] == dependency
        audit['dependency'] = dependency
        assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
        corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
        assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
        total = audit_case(corpus, report['target'], dependency['statuses'][0])
        audit['target_status'] = report['target']['status']
        print('Independent N46 target verified', report['target']['status'], flush=True)
        assert report['target_searches'] == 1 and len(report['controls']) == 16
        for i, (raw, entry) in enumerate(zip(old.raw_controls(corpus), report['controls'])):
            assert entry['index'] == i
            total += audit_case(raw, entry, dependency['statuses'][i + 1])
            audit['control_statuses'].append(entry['status'])
            print('Independent N46 control verified', i, entry['status'], flush=True)
        assert report['new_tests'] == total <= 705500000
        audit['new_tests_verified'] = total
    audit['scope'] = 'Frozencommon83reset/nonzerocap26/fixedreserve-strides/ordinaryfirstcells;notplaintextorunequalcyclebasepermutations.'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N46 independent class/orbit/token/transcript/reverseUNSAT/dependency/budget audit')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
