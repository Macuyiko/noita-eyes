"""N48 independent inverse ownership, grouped scopes and position mechanics."""
import hashlib
import itertools
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.token_union import check as old

digest, sha, prefix, NAMES, LENGTHS = old.digest, old.sha, old.prefix, old.NAMES, old.LENGTHS


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N48|2026102848|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def base(n):
    return [0, 1] + list(range(3, n)) + [2]


def physical(codes, initial):
    n = len(initial)
    positions, raw = [initial.index(c) for c in range(n)], []
    update = base(n)
    for h in codes:
        assert 0 < h < n
        card, top = positions.index(h), positions.index(0)
        positions[card], positions[top] = 0, h
        raw.append(card)
        positions = [update[p] for p in positions]
    return raw


def all_rows(raw, H, n=83):
    observations = {c: [] for c in range(n) if c != H}
    for name, row in raw.items():
        attached, top, clock = {c: c for c in observations}, H, 0
        for t, card in enumerate(row):
            assert card != top
            token = next(b for b, carrier in attached.items() if carrier == card)
            observations[token].append({'panel': name, 'position': t, 'residue': clock})
            attached[token], top = top, card
            clock = (clock + 1) % (n - 2)
    rows = [{'token': token, 'residues': sorted({e['residue'] for e in es}), 'count': len(es), 'occurrences': es}
            for token, es in observations.items()]
    return sorted(rows, key=lambda r: (-len(r['residues']), -r['count'], r['token']))


def groups(raw, H, n=83, cap=26, size=8):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO', 'witness': {'panel': name, 'position': 0, 'card': H}}
    rows = all_rows(raw, H, n)
    by_token = {r['token']: r for r in rows}
    alternatives = []
    for f in range(n):
        if f == H:
            continue
        chosen = [r for r in rows if r['token'] != f][:min(size, n - 2)]
        count = by_token[f]['count']
        budget = cap - bool(count)
        member = {'fixed_token': f, 'occurrences': count, 'fixed_selector_cost': int(bool(count))}
        found = next((g for g in alternatives if g['cyclic_cap'] == budget and g['selected'] == chosen), None)
        if found is None:
            found = {'selected': chosen, 'cyclic_cap': budget, 'members': []}
            alternatives.append(found)
        found['members'].append(member)
    return {'top': H, 'status': 'GROUPS', 'all_patterns_sha256': digest(rows),
            'all_tokens_observed': all(r['count'] > 0 for r in rows), 'groups': alternatives}


def group_metadata(expected, actual, H, n):
    assert len(actual) == len(expected)
    for e, a in zip(expected, actual):
        for k in ('selected', 'cyclic_cap', 'members'):
            assert a[k] == e[k], k
        assert all(m['fixed_token'] not in {r['token'] for r in a['selected']} for m in a['members'])
    members = [m['fixed_token'] for g in actual for m in g['members']]
    assert sorted(members) == [c for c in range(n) if c != H]


def audit_top(raw, stored, H, n=83, cap=26, size=8, limit=500000):
    expected = groups(raw, H, n, cap, size)
    if expected['status'] == 'REJECTED_TOP_ZERO':
        assert stored == expected
        return 0
    for k in ('top', 'all_patterns_sha256', 'all_tokens_observed'):
        assert stored[k] == expected[k]
    group_metadata(expected['groups'], stored['groups'], H, n)
    total = 0
    for g in stored['groups']:
        s = g['search']
        assert (s['m'], s['cap'], s['limit']) == (n - 2, g['cyclic_cap'], limit)
        assert g['status'] == s['status']
        total += old.audit_search(g['selected'], s)
    excluded = all(g['status'] == 'UNSAT_SUBSET' for g in stored['groups'])
    assert stored['status'] == ('EXCLUDED_TOP_ALL_FIXED_TOKENS' if excluded else 'UNKNOWN_TOP')
    assert stored['tests'] == total
    return total


def audit_screen(raw, screen):
    n, cap, size, limit = (screen[k] for k in ('n', 'cap', 'subset_size', 'limit_per_group'))
    assert screen['visited_tops'] == len(screen['entries']) == n
    tests = sum(audit_top(raw, e, H, n, cap, size, limit) for H, e in enumerate(screen['entries']))
    excluded = all(e['status'] in ('REJECTED_TOP_ZERO', 'EXCLUDED_TOP_ALL_FIXED_TOKENS') for e in screen['entries'])
    assert screen['status'] == ('EXCLUDED_STATIC_PLUS_CYCLE_MODEL' if excluded else 'UNKNOWN_FULL_MODEL')
    assert screen['tests'] == tests
    assert screen['groups_searched'] == sum(len(e.get('groups', [])) for e in screen['entries'])
    return tests


def sample(role, i, n=83, cap=26, sizes=None, stationary_active=False, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    initial = rng.sample(range(n), n)
    active = [1] + rng.sample(range(2, n), cap - 1) if stationary_active else rng.sample(range(1, n), cap)
    sizes = sizes if sizes is not None else dict(zip(NAMES, LENGTHS))
    codes = {name: [rng.choice(active) for _ in range(length)] for name, length in sizes.items()}
    raw = {name: physical(row, initial) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'selectors': active, 'codes': codes, 'raw': raw, 'base': base(n)}


def validate_true(p):
    initial, active = p['initial'], p['selectors']
    n = len(initial)
    H, fixed = initial[:2]
    for r in all_rows(p['raw'], H, n):
        for e in r['occurrences']:
            h = 1 if r['token'] == fixed else 2 + (initial.index(r['token']) - 2 + e['residue']) % (n - 2)
            assert h == p['codes'][e['panel']][e['position']] and h in active
    assert {name: physical(row, initial) for name, row in p['codes'].items()} == p['raw']


def tiny_inputs():
    rng, data = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            raw = sample('tiny', i, 5, 2, {str(j): 12 for j in range(3)}, rng=rng)['raw']
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        data.append(raw)
    return data


def oracle(raw, H, f, selected, n=5, cap=2):
    labels = [c for c in range(n) if c not in (H, f)]
    yes = False
    for order in itertools.permutations(labels):
        if order[0] != selected[0]['token']:
            continue
        initial, active = [H, f] + list(order), set()
        for values in raw.values():
            positions = [initial.index(c) for c in range(n)]
            for c in values:
                h, top = positions[c], positions.index(0)
                if h == 0:
                    active.add(-1)
                    break
                active.add(h)
                positions[c], positions[top] = 0, h
                positions = [base(n)[p] for p in positions]
        yes |= -1 not in active and len(active) <= cap
    return yes


def prior_keys():
    value = old.prior_keys()
    for folder in ('token_union', 'reserve_stride_classes', 'orbit_completion'):
        report = json.loads((ROOT / f'results/{folder}_preflight.json').read_text())
        for p in report['gates']['positives']:
            value.setdefault(p['key_sha256'], []).append([folder, p['index']])
    return value


def conjugacy():
    summaries = []
    for n in range(4, 10):
        canonical = base(n)
        cases = []
        # Deliberately enumerate permutations, not producer's cycle listings.
        for images in itertools.permutations(range(1, n)):
            P = [0] + list(images)
            fixed = [p for p in range(1, n) if P[p] == p]
            if len(fixed) != 1:
                continue
            f = fixed[0]
            start = min(set(range(1, n)) - {f})
            cycle, p = [], start
            while p not in cycle:
                cycle.append(p)
                p = P[p]
            if p != start or len(cycle) != n - 2:
                continue
            mapping = [0, f] + cycle
            for p in range(n):
                assert mapping[canonical[p]] == P[mapping[p]]
                for h in range(1, n):
                    image = h if p == 0 else 0 if p == h else p
                    other = mapping[h] if mapping[p] == 0 else 0 if mapping[p] == mapping[h] else mapping[p]
                    assert mapping[image] == other
            cases.append(P)
        assert len(cases) == (n - 1) * math.factorial(n - 3)
        summaries.append({'n': n, 'bases': len(cases), 'base_images': len(cases) * n,
                          'swap_images': len(cases) * n * (n - 1), 'bases_sha256': digest(sorted(cases))})
    return summaries


def code_hashes():
    here = ROOT / 'experiments/static_reserve_point'
    paths = list(here.glob('*.py')) + [here / 'PROTOCOL.md']
    paths += list((ROOT / 'experiments/token_union').glob('*.py'))
    paths += [ROOT / 'experiments/token_union/PROTOCOL.md', ROOT / 'data/corpus.json', ROOT / 'data/relations.json',
              ROOT / 'experiments/conditional_gap/check.py', ROOT / 'experiments/conditional_gap/contexts.json',
              ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt']
    paths += [ROOT / 'results' / name for name in ('conditional_gap.json', 'reserve_assignment.json', 'unknown_top.json',
              'joint_reserve_language.json', 'joint_reserve_language_audit.json', 'token_union_preflight.json',
              'reserve_stride_classes_preflight.json', 'orbit_completion_preflight.json', 'orbit_completion.json',
              'orbit_completion_audit.json')]
    return {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in sorted(set(paths))}


def dependency_bindings():
    expected = {'orbit_completion.json': '80f4d08049762dbf25054439ef679d64868819b335dec43dca667cc2584e1f26',
                'orbit_completion_audit.json': '04987dea2e2aded3f5c7a5acd8a4c99d1aae5b6cb8ad82e0d1a7887ac437b560'}
    for name, value in expected.items():
        assert sha(ROOT / 'results' / name) == value
    prior = json.loads((ROOT / 'results/orbit_completion.json').read_text())
    for relative, value in prior['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    audit = json.loads((ROOT / 'results/orbit_completion_audit.json').read_text())
    assert audit['report_sha256'] == expected['orbit_completion.json']
    assert audit['combined_fixed_stride_family_status'] == 'EXCLUDED_FIXED_STRIDE_FAMILY'
    return expected


def scope_negatives(raw, entry, H):
    expected = groups(raw, H, 5, 2, 3)
    tested = []
    for kind in ('missing_fixed_token', 'duplicate_fixed_token', 'wrong_fixed_selector_cost', 'wrong_modulus'):
        bad = json.loads(json.dumps(entry))
        if kind == 'missing_fixed_token':
            bad['groups'][0]['members'].pop()
        elif kind == 'duplicate_fixed_token':
            bad['groups'][0]['members'].append(bad['groups'][0]['members'][0])
        elif kind == 'wrong_fixed_selector_cost':
            bad['groups'][0]['members'][0]['fixed_selector_cost'] ^= 1
        else:
            bad['groups'][0]['search']['m'] += 1
        try:
            if kind == 'wrong_modulus':
                audit_top(raw, bad, H, 5, 2, 3)
            else:
                group_metadata(expected['groups'], bad['groups'], H, 5)
        except AssertionError:
            tested.append(kind)
        else:
            raise AssertionError('bad scope accepted: ' + kind)
    return tested


def audit_preflight(report):
    assert report['schema'] == 'eyes-static-reserve-preflight-v1'
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert report['dependencies'] == dependency_bindings()
    g = report['gates']
    assert g['conjugacy'] == conjugacy()
    assert len(g['mechanics']) == 64
    for i, entry in enumerate(g['mechanics']):
        n = 5 if i % 2 == 0 else 7
        p = sample('mechanics', i, n, 3, {'0': 25, '1': 25})
        validate_true(p)
        assert entry == {'index': i, 'plant_sha256': digest(p), 'base_sha256': digest(base(n))}
    data = tiny_inputs()
    assert len(g['tiny']) == 64
    for i, (raw, entry) in enumerate(zip(data, g['tiny'])):
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        screen = entry['screen']
        assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_group']) == (5, 2, 3, 500000)
        audit_screen(raw, screen)
        expected_oracle = []
        for b in screen['entries']:
            values = []
            if b['status'] != 'REJECTED_TOP_ZERO':
                for group in b['groups']:
                    for member in group['members']:
                        yes = oracle(raw, b['top'], member['fixed_token'], group['selected'])
                        assert group['status'] == ('SAT_SUBSET' if yes else 'UNSAT_SUBSET')
                        values.append({'fixed_token': member['fixed_token'], 'feasible': yes})
            expected_oracle.append(sorted(values, key=lambda e: e['fixed_token']) if values else None)
        assert entry['oracle'] == expected_oracle
    plants = [sample('positive', i, stationary_active=True) for i in range(16)]
    oldkeys, seen, records = prior_keys(), set(), []
    for i, p in enumerate(plants):
        pair = digest({'initial': p['initial'], 'selectors': p['selectors']})
        records.append({'index': i, 'pair_sha256': pair, 'prior_matches': oldkeys.get(pair, []),
                        'duplicate_new': pair in seen, 'exposed': pair in seen or pair in oldkeys})
        seen.add(pair)
    assert g['key_exposure'] == records and len(g['positives']) == 16
    failures = []
    for i, (p, exposure, entry) in enumerate(zip(plants, records, g['positives'])):
        validate_true(p)
        assert entry['index'] == i and entry['plant_sha256'] == digest(p)
        assert entry['base_sha256'] == digest(p['base'])
        assert entry['key_sha256'] == digest({'initial': p['initial'], 'selectors': p['selectors'], 'base': p['base']})
        assert entry['raw_coverage'] == len({c for row in p['raw'].values() for c in row})
        if exposure['exposed']:
            assert entry['entry'] is None and entry['status'] == 'UNKNOWN_EXPOSED_KEY'
            failures.append(i)
            continue
        H, f = p['initial'][:2]
        audit_top(prefix(p['raw']), entry['entry'], H)
        containing = next(j for j, group in enumerate(entry['entry']['groups']) if f in [m['fixed_token'] for m in group['members']])
        status = entry['entry']['groups'][containing]['status']
        assert entry['true_group'] == containing and entry['status'] == status
        if status != 'SAT_SUBSET':
            failures.append(i)
    assert g['positive_failures'] == failures and g['capability_gate_passed'] == (not failures)
    original = json.loads((ROOT / 'results/token_union_preflight.json').read_text())['gates']
    assert g['reference_budgets'] == original['budgets']
    for s in g['reference_budgets'].values():
        old.audit_search(original['unit_rows'], s)
    assert g['bad_witnesses'] == ['duplicate_q', 'wrong_union', 'over_cap']
    for kind in g['bad_witnesses']:
        bad = json.loads(json.dumps(original['budgets']['500000']))
        if kind == 'duplicate_q':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            old.witness(original['unit_rows'], bad)
        except AssertionError:
            pass
        else:
            raise AssertionError('bad witness accepted')
    assert len(g['budget_screens']) == 4
    for limit, screen in zip((0, 1, 7, 8), g['budget_screens']):
        assert screen['limit_per_group'] == limit
        audit_screen(data[0], screen)
    fixture = next(e for e in g['tiny'][0]['screen']['entries'] if e['status'] != 'REJECTED_TOP_ZERO')
    assert g['scope_negatives'] == scope_negatives(data[0], fixture, fixture['top'])
    if records[0]['exposed']:
        assert g['transported_renamings'] == []
    else:
        p = plants[0]
        H, f = p['initial'][:2]
        source_group = g['positives'][0]['entry']['groups'][g['positives'][0]['true_group']]
        assert len(g['transported_renamings']) == 16
        for i, entry in enumerate(g['transported_renamings']):
            rename = random.Random(seed('rename', i)).sample(range(83), 83)
            raw = {name: [rename[c] for c in row] for name, row in prefix(p['raw']).items()}
            lookup = {r['token']: r for r in all_rows(raw, rename[H])}
            selected = [{**r, 'token': rename[r['token']]} for r in source_group['selected']]
            members = [{**m, 'fixed_token': rename[m['fixed_token']]} for m in source_group['members']]
            assert all(lookup[r['token']] == r for r in selected)
            assert all(lookup[m['fixed_token']]['count'] == m['occurrences'] and
                       int(m['occurrences'] > 0) == m['fixed_selector_cost'] for m in members)
            assert entry['index'] == i and entry['raw_sha256'] == digest(raw) and entry['top'] == rename[H] and entry['true_fixed_token'] == rename[f]
            assert entry['selected'] == selected and entry['members'] == members and entry['cyclic_cap'] == source_group['cyclic_cap']
            old.audit_search(selected, entry['search'])
            for field in ('status', 'counts', 'positions', 'union'):
                assert entry['search'][field] == source_group['search'][field]
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert g['control_hashes'] == [digest(raw) for raw in old.raw_controls(corpus)]
    return {'conjugacy_bases': sum(e['bases'] for e in g['conjugacy']), 'mechanics_cases': 64,
            'tiny_cases': 64, 'tiny_tops': 320, 'positive_cases': 16, 'positive_failures': failures,
            'capability_gate_passed': not failures, 'budget_screens': 4, 'witness_negatives': 3,
            'scope_negatives': 4, 'transported_renamings': len(g['transported_renamings']), 'controls_regenerated': 16}


def load_case(reference, name):
    assert reference['path'] == f'results/static_reserve_point/{name}.json'
    path = ROOT / reference['path']
    assert sha(path) == reference['sha256']
    return json.loads(path.read_text())


def case_stats(screen):
    gs = [g for e in screen['entries'] for g in e.get('groups', [])]
    return {'tops': screen['visited_tops'], 'groups': len(gs), 'tests': screen['tests'],
            'sat_groups': sum(g['status'] == 'SAT_SUBSET' for g in gs),
            'unsat_groups': sum(g['status'] == 'UNSAT_SUBSET' for g in gs),
            'budget_unknown_groups': sum(g['status'] == 'UNKNOWN_BUDGET' for g in gs),
            'direct_top_rejections': sum(e['status'] == 'REJECTED_TOP_ZERO' for e in screen['entries'])}


def main():
    path = ROOT / 'results/static_reserve_point.json'
    output = ROOT / 'results/static_reserve_point_audit.json'
    assert not output.exists(), 'Preserve original N48 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-static-reserve-v1' and report['run_status'].startswith('finished;')
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert report['dependencies'] == dependency_bindings()
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_cells'] == 688
    assert report['target_key'] is None and report['target_key_sha256'] is None
    assert report['language_fits'] == report['plaintext_equalities_used'] == report['suffix_constraint_calculations'] == 0
    preflight = json.loads((ROOT / 'results/static_reserve_point_preflight.json').read_text())
    gates = audit_preflight(preflight)
    assert report['capability_gate_passed'] == gates['capability_gate_passed']
    audit = {'schema': 'eyes-static-reserve-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'preflight': gates, 'target_status': None, 'controls': [], 'position_tests_verified': 0,
             'scope': 'Onlycommon83reset/nonzerocap26/swap-top/basefixestop+one-reservepoint+81cycle/ordinaryfirstcells;nototherunequalcyclesorplaintext.'}
    empty = {'tops': 0, 'groups': 0, 'tests': 0, 'sat_groups': 0, 'unsat_groups': 0, 'budget_unknown_groups': 0, 'direct_top_rejections': 0}
    if not gates['capability_gate_passed']:
        assert report['target'] is None and report['controls'] == [] and report['stats'] == empty and report['target_searches'] == 0
    else:
        assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
        corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
        assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
        entries, raws = [report['target']] + report['controls'], [corpus] + old.raw_controls(corpus)
        assert len(entries) == len(raws) == 17 and report['target_searches'] == 1
        stats = dict(empty)
        for i, (raw, entry) in enumerate(zip(raws, entries)):
            name = 'target' if i == 0 else f'control_{i - 1}'
            if i:
                assert entry['index'] == i - 1
            payload = load_case(entry['artifact'], name)
            train = prefix(raw)
            assert payload['raw_sha256'] == digest(raw) and payload['prefix_sha256'] == digest(train)
            assert len({c for row in train.values() for c in row}) == 83
            screen = payload['screen']
            assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_group']) == (83, 26, 8, 500000)
            audit_screen(train, screen)
            assert entry['status'] == screen['status'] and entry['stats'] == case_stats(screen)
            for e in screen['entries']:
                if e['status'] != 'REJECTED_TOP_ZERO':
                    assert e['all_tokens_observed'] and len(e['groups']) <= 9
                    assert all(g['cyclic_cap'] == 25 and all(m['fixed_selector_cost'] == 1 for m in g['members']) for g in e['groups'])
            for k, value in case_stats(screen).items():
                stats[k] += value
            if i == 0:
                audit['target_status'] = screen['status']
            else:
                audit['controls'].append({'index': i - 1, 'status': screen['status'], 'tests': screen['tests']})
            print('Independent N48 case verified', name, screen['status'], flush=True)
        assert report['stats'] == stats and stats['tests'] <= 6349500000
        audit['position_tests_verified'] = stats['tests']
        audit['stats_verified'] = stats
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N48 scope/conjugacy/inverse-clock81/groupcoverage/forward+reverseUNSAT/budget/source audit')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
