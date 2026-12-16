"""N47 independent inverse-token, order-statistic capacity and frozenset audit."""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_stride_classes import check as prior

digest, sha, prefix = prior.digest, prior.sha, prior.prefix


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N47|2026102847|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def patterns(raw, H, n=83, size=8):
    value = prior.patterns(raw, H, n, n - 1, 2)
    if value['status'] == 'REJECTED_TOP_ZERO':
        return value
    rows = value['selected']
    return {**value, 'selected': rows[:min(size, n - 1)],
            'richness': [{'token': r['token'], 'richness': len(r['residues'])} for r in rows]}


def capacity(richness, depth, used, union, m=82, cap=26):
    """Order-statistic threshold reduction, not producer's pair-by-pair test."""
    half = m // 2
    even_used = sum(p % 2 == 0 for p in used)
    odd_used = len(used) - even_used
    if max(even_used, odd_used) > half:
        return False, None, 0
    remaining = sorted(richness[depth:], reverse=True)
    free_even, free_odd = half - even_used, half - odd_used
    A = max(sum(p % 2 == 0 for p in union), remaining[free_odd] if free_odd < len(remaining) else 0)
    B = max(sum(p % 2 == 1 for p in union), remaining[free_even] if free_even < len(remaining) else 0)
    maximum = max(remaining, default=0)
    # With b>=B,a>=A, either a or b must cover maximum. These are the
    # lexicographically minimal candidates for those two possibilities.
    possible = [(A, max(B, maximum)), (max(A, maximum), B)]
    possible = [(a, b) for a, b in possible if 0 <= a <= half and 0 <= b <= half and a + b <= cap]
    if not possible:
        return False, None, (cap + 1) * (cap + 2) // 2
    a, b = min(possible)
    checks = sum(cap - j + 1 for j in range(a)) + b + 1
    return True, [a, b], checks


def exhaustive_capacity(richness, depth, used, union, m, cap):
    half = m // 2
    e, o = sum(p % 2 == 0 for p in used), sum(p % 2 == 1 for p in used)
    E, O = sum(p % 2 == 0 for p in union), sum(p % 2 == 1 for p in union)
    if max(e, o) > half:
        return False, None, 0
    feasible = []
    for b in range(cap, -1, -1):
        for a in range(cap - b, -1, -1):
            if a > half or b > half or a < E or b < O:
                continue
            for assignment in itertools.product((0, 1), repeat=len(richness) - depth):
                if assignment.count(0) != half - e or assignment.count(1) != half - o:
                    continue
                if all(r <= (a if parity == 0 else b) for r, parity in zip(richness[depth:], assignment)):
                    feasible.append((a, b))
                    break
    if not feasible:
        return False, None, (cap + 1) * (cap + 2) // 2
    a, b = min(feasible)
    return True, [a, b], sum(cap - j + 1 for j in range(a)) + b + 1


class Budget(Exception):
    pass


def enumeration(rows, richness, m=82, cap=26, limit=500000, reverse=False):
    values = [r['richness'] for r in richness]
    header = {'m': m, 'cap': cap, 'limit': limit, 'patterns_sha256': digest(rows), 'richness_sha256': digest(richness)}
    trace = hashlib.sha256(json.dumps(header, sort_keys=True, separators=(',', ':')).encode())
    width = (m + 7) // 8
    shifts = [[frozenset((d + p) % m for d in row['residues']) for p in range(m)] for row in rows]
    failed = set()
    counts = {k: 0 for k in ('tests', 'calls', 'expanded_states', 'cache_hits', 'used_prunes', 'union_prunes',
                             'capacity_calls', 'capacity_pairs', 'capacity_prunes')}

    def bits(xs):
        return sum(2 ** x for x in xs)

    def tick():
        if counts['tests'] == limit:
            trace.update(b'B')
            raise Budget
        counts['tests'] += 1

    def permitted(depth, used, union):
        counts['capacity_calls'] += 1
        yes, pair, checks = capacity(values, depth, used, union, m, cap)
        counts['capacity_pairs'] += checks
        trace.update(b'A' + checks.to_bytes(4, 'little'))
        if yes:
            trace.update(b'Y' + bytes(pair))
        else:
            counts['capacity_prunes'] += 1
            trace.update(b'N')
        return yes

    def dfs(depth, used, union, path):
        counts['calls'] += 1
        trace.update(b'E' + bytes([depth]) + bits(used).to_bytes(width, 'little') + bits(union).to_bytes(width, 'little'))
        if depth == len(rows):
            trace.update(b'W')
            return path
        state = (depth, used, union)
        if state in failed:
            counts['cache_hits'] += 1
            trace.update(b'M')
            return None
        counts['expanded_states'] += 1
        trace.update(b'X')
        for p in (range(m - 1, -1, -1) if reverse else range(m)):
            tick()
            trace.update(b'T' + bytes([p]))
            if p in used:
                counts['used_prunes'] += 1
                trace.update(b'U')
                continue
            covered = union | shifts[depth][p]
            if len(covered) > cap:
                counts['union_prunes'] += 1
                trace.update(b'P')
                continue
            new_used = used | {p}
            if not permitted(depth + 1, new_used, covered):
                continue
            trace.update(b'C')
            answer = dfs(depth + 1, new_used, covered, path + [p])
            if answer is not None:
                return answer
        failed.add(state)
        trace.update(b'F')
        return None

    path = None
    try:
        tick()
        root = shifts[0][0]
        trace.update(b'R' + bits(root).to_bytes(width, 'little'))
        if len(root) > cap:
            counts['union_prunes'] += 1
            trace.update(b'P')
        elif permitted(1, frozenset({0}), root):
            path = dfs(1, frozenset({0}), root, [0])
        status = 'SAT_SUBSET_CAPACITY' if path is not None else 'UNSAT_SUBSET_CAPACITY'
    except Budget:
        status = 'UNKNOWN_BUDGET'
    union = sorted({(d + p) % m for row, p in zip(rows, path) for d in row['residues']}) if path is not None else None
    pair = capacity(values, len(rows), set(path), set(union), m, cap)[1] if path is not None else None
    occupancy = [sum(p % 2 == parity for p in path) for parity in (0, 1)] if path is not None else None
    return {**header, 'status': status, 'counts': counts, 'positions': path, 'union': union, 'capacity_pair': pair, 'used_parity_counts': occupancy,
            'failed_states': len(failed),
            'failed_states_sha256': digest(sorted([[d, bits(u), bits(v)] for d, u, v in failed])),
            'search_sha256': trace.hexdigest()}


def witness(rows, richness, result):
    assert result['patterns_sha256'] == digest(rows) and result['richness_sha256'] == digest(richness)
    assert [r['token'] for r in rows] == [r['token'] for r in richness[:len(rows)]]
    assert len(richness) == result['m'] and all(len(r['residues']) == richness[i]['richness'] for i, r in enumerate(rows))
    assert len({r['token'] for r in richness}) == len(richness)
    prior.old.witness(rows, result)
    assert result['used_parity_counts'] == [sum(p % 2 == parity for p in result['positions']) for parity in (0, 1)]
    yes, pair, _ = capacity([r['richness'] for r in richness], len(rows), set(result['positions']), set(result['union']), result['m'], result['cap'])
    assert yes and pair == result['capacity_pair']


def audit_search(rows, richness, result):
    assert result['counts']['tests'] <= result['limit']
    expected = enumeration(rows, richness, result['m'], result['cap'], result['limit'])
    assert result == expected
    if result['status'] == 'SAT_SUBSET_CAPACITY':
        witness(rows, richness, result)
    elif result['status'] == 'UNSAT_SUBSET_CAPACITY':
        reverse = enumeration(rows, richness, result['m'], result['cap'], result['limit'], True)
        assert reverse['status'] == result['status'] and reverse['counts'] == result['counts']
        assert reverse['failed_states_sha256'] == result['failed_states_sha256']
    return result['counts']['tests']


def sample(role, i, n=83, cap=26, sizes=None, rng=None):
    rng = rng if rng is not None else random.Random(seed(role, i))
    return prior.sample(role, i, n, 2, cap, sizes, rng)


def tiny_inputs():
    rng, data = random.Random(seed('tiny', 0)), []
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
        data.append(raw)
    return data


def prior_keys():
    value = prior.prior_keys()
    for p in json.loads((ROOT / 'results/reserve_stride_classes_preflight.json').read_text())['gates']['positives']:
        value.setdefault(p['key_sha256'], []).append(['reserve_stride_classes', p['index']])
    return value


def audit_screen(raw, screen):
    n, cap, size, limit = (screen[k] for k in ('n', 'cap', 'subset_size', 'limit_per_top'))
    assert screen['stride'] == 2 and len(screen['entries']) == n
    total = 0
    for H, entry in enumerate(screen['entries']):
        expected = patterns(raw, H, n, size)
        if expected['status'] == 'REJECTED_TOP_ZERO':
            assert entry == expected
        else:
            for k in ('top', 'selected', 'all_patterns_sha256', 'richness'):
                assert entry[k] == expected[k]
            s = entry['search']
            assert (s['m'], s['cap'], s['limit']) == (n - 1, cap, limit) and s['status'] == entry['status']
            total += audit_search(expected['selected'], expected['richness'], s)
    excluded = all(e['status'] in ('REJECTED_TOP_ZERO', 'UNSAT_SUBSET_CAPACITY') for e in screen['entries'])
    assert screen['status'] == ('EXCLUDED_CLASS2_PREFIX_MODEL' if excluded else 'UNKNOWN_FULL_MODEL')
    assert screen['tests'] == total
    return total


def code_hashes():
    here = ROOT / 'experiments/orbit_completion'
    value = prior.code_hashes()
    value.update({str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in list(here.glob('*.py')) + [here / 'PROTOCOL.md']})
    for name in ('reserve_stride_classes.json', 'reserve_stride_classes_audit.json', 'reserve_stride_classes_preflight.json'):
        value['results/' + name] = sha(ROOT / 'results' / name)
    return value


def dependency_replay():
    expected = {'reserve_stride_classes.json': '586ad5145559cf83d94c71124d4181327d63b3ad51dc7f67a8a85b0ffaaa9749',
                'reserve_stride_classes_audit.json': 'db1db0fd587adfc4ffa242056ba454eaeddef6fe1910d144caab96d4a4b2df5d',
                'reserve_stride_classes_preflight.json': 'a636c41af33f6ac47a14f232aeb7049a8d14db1b4b3c166d9528815b448f0b89'}
    for name, value in expected.items():
        assert sha(ROOT / 'results' / name) == value
    report = json.loads((ROOT / 'results/reserve_stride_classes.json').read_text())
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    preflight = json.loads((ROOT / 'results/reserve_stride_classes_preflight.json').read_text())
    prior.audit_preflight(preflight)
    dep = prior.dependency_replay()
    assert dep == report['dependency']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    entries = [report['target']] + report['controls']
    raws = [corpus] + prior.old.raw_controls(corpus)
    tests = 0
    for i, (raw, entry) in enumerate(zip(raws, entries)):
        tests += prior.audit_case(raw, entry, dep['statuses'][i])
        print('Reused N46 proof/result verified', i, entry['status'], flush=True)
    assert len(entries) == len(raws) == 17 and tests == report['new_tests'] == 69822483
    return {'hashes': expected, 'n46_tests_verified': tests, 'n45_tests_verified': dep['tests_verified'],
            'screens_verified': 17, 'n46_statuses': [e['status'] for e in entries],
            'other_classes_excluded': all(all(e['class_statuses'][str(s)].startswith('EXCLUDED_') for s in (0, 1, 41)) for e in entries)}


def capacity_fixture(i):
    rng = random.Random(seed('capacity', i))
    m = 4 if i % 2 == 0 else 6
    cap = m // 2
    richness = sorted([rng.randrange(m // 2 + 2) for _ in range(m)], reverse=True)
    depth = rng.randrange(m + 1)
    used = rng.sample(range(m), depth)
    size = rng.randrange(m + 1)
    union = rng.sample(range(m), size)
    expected = exhaustive_capacity(richness, depth, set(used), set(union), m, cap)
    assert expected == capacity(richness, depth, set(used), set(union), m, cap)
    return {'index': i, 'm': m, 'cap': cap, 'richness': richness, 'depth': depth, 'used': used,
            'union': union, 'feasible': expected[0], 'pair': expected[1], 'pair_checks': expected[2]}


def witness_fixture():
    rows = [{'token': 0, 'residues': [0, 2]}, {'token': 1, 'residues': [0, 2]}]
    richness = [{'token': i, 'richness': 2 if i < 2 else 0} for i in range(4)]
    return rows, richness


def witness_negatives(result):
    rows, rich = witness_fixture()
    assert result['status'] == 'SAT_SUBSET_CAPACITY'
    witness(rows, rich, result)
    tested = []
    for kind in ('wrong_mask', 'duplicate_q', 'no_capacity_split', 'wrong_remaining_token', 'wrong_occupancy'):
        bad = json.loads(json.dumps(result))
        actual_rows, actual_rich = json.loads(json.dumps(rows)), json.loads(json.dumps(rich))
        if kind == 'wrong_mask':
            bad['union'] = []
        elif kind == 'duplicate_q':
            bad['positions'][1] = 0
        elif kind == 'no_capacity_split':
            actual_rows = rows[:1]
            actual_rich = [{'token': i, 'richness': 2 if i < 2 else 1} for i in range(4)]
            bad.update({'patterns_sha256': digest(actual_rows), 'richness_sha256': digest(actual_rich),
                        'positions': [0], 'union': [0, 2], 'used_parity_counts': [1, 0], 'capacity_pair': [2, 0]})
        elif kind == 'wrong_remaining_token':
            actual_rich[-1]['token'] = 0
            bad['richness_sha256'] = digest(actual_rich)
        else:
            bad['used_parity_counts'] = [0, 2]
        try:
            witness(actual_rows, actual_rich, bad)
        except AssertionError:
            tested.append(kind)
        else:
            raise AssertionError('bad completion witness accepted: ' + kind)
    return tested


def audit_preflight(report):
    assert report['schema'] == 'eyes-orbit-completion-preflight-v1'
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    g = report['gates']
    assert g['capacity'] == [capacity_fixture(i) for i in range(128)]
    assert len(g['tiny']) == 64
    data = tiny_inputs()
    for i, (raw, entry) in enumerate(zip(data, g['tiny'])):
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        screen = entry['screen']
        assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_top']) == (5, 2, 4, 500000)
        audit_screen(raw, screen)
        oracle = []
        for b in screen['entries']:
            if b['status'] == 'REJECTED_TOP_ZERO':
                oracle.append(None)
            else:
                yes = prior.tiny_oracle(raw, b['top'], b['selected'])
                assert b['status'] == ('SAT_SUBSET_CAPACITY' if yes else 'UNSAT_SUBSET_CAPACITY')
                oracle.append(yes)
        assert entry['oracle'] == oracle
    seen, existing, failures = set(), prior_keys(), []
    assert len(g['positives']) == 16
    for i, entry in enumerate(g['positives']):
        p = sample('positive', i)
        prior.validate_true(p)
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposed = key in existing or key in seen
        seen.add(key)
        assert entry['index'] == i and entry['plant_sha256'] == digest(p) and entry['key_sha256'] == key
        assert entry['exposed_or_duplicate'] == exposed and entry['prior_key_matches'] == existing.get(key, [])
        assert entry['raw_coverage'] == len({c for row in p['raw'].values() for c in row})
        expected = patterns(prefix(p['raw']), p['initial'][0])
        assert entry['patterns'] == expected
        s = entry['search']
        assert (s['m'], s['cap'], s['limit']) == (82, 26, 500000)
        audit_search(expected['selected'], expected['richness'], s)
        if exposed or s['status'] != 'SAT_SUBSET_CAPACITY':
            failures.append(i)
    assert g['positive_failures'] == failures and g['capability_gate_passed'] == (not failures)
    original = json.loads((ROOT / 'results/token_union_preflight.json').read_text())
    assert g['reference_budgets'] == original['gates']['budgets']
    for s in g['reference_budgets'].values():
        prior.old.audit_search(original['gates']['unit_rows'], s)
    assert g['reference_bad_witnesses'] == original['gates']['corrupt_witness_negatives']
    for kind in g['reference_bad_witnesses']:
        bad = json.loads(json.dumps(g['reference_budgets']['500000']))
        if kind == 'duplicate_position':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            prior.old.witness(original['gates']['unit_rows'], bad)
        except AssertionError:
            pass
        else:
            raise AssertionError('corrupt reference witness accepted')
    assert len(g['budget_screens']) == 4
    for limit, screen in zip((0, 1, 7, 8), g['budget_screens']):
        assert screen['limit_per_top'] == limit
        audit_screen(data[0], screen)
    rows, rich = witness_fixture()
    audit_search(rows, rich, g['witness_fixture'])
    assert g['witness_negatives'] == witness_negatives(g['witness_fixture'])
    p = sample('positive', 0)
    initial_pattern = g['positives'][0]['patterns']
    assert len(g['transported_renamings']) == 16
    for i, entry in enumerate(g['transported_renamings']):
        mapping = random.Random(seed('rename', i)).sample(range(83), 83)
        raw = {name: [mapping[c] for c in row] for name, row in prefix(p['raw']).items()}
        all_rows = prior.patterns(raw, mapping[p['initial'][0]], 83, 82, 2)['selected']
        by_token = {r['token']: r for r in all_rows}
        rows = [{**r, 'token': mapping[r['token']]} for r in initial_pattern['selected']]
        rich = [{**r, 'token': mapping[r['token']]} for r in initial_pattern['richness']]
        assert all(by_token[r['token']] == r for r in rows)
        assert all(len(by_token[r['token']]['residues']) == r['richness'] for r in rich)
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        assert entry['selected'] == rows and entry['richness'] == rich
        audit_search(rows, rich, entry['search'])
        for field in ('status', 'counts', 'positions', 'union', 'capacity_pair', 'used_parity_counts'):
            assert entry['search'][field] == g['positives'][0]['search'][field]
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert g['control_hashes'] == [digest(raw) for raw in prior.old.raw_controls(corpus)]
    return {'capacity_fixtures': 128, 'tiny_cases': 64, 'tiny_tops': 320, 'positive_subsets': 16,
            'positive_failures': failures, 'capability_gate_passed': not failures, 'witness_negatives': len(g['witness_negatives']),
            'reference_budget_limits': [0, 1, 7, 8, 500000], 'new_budget_screens': 4, 'transported_renamings': 16,
            'controls_regenerated': 16}


def main():
    path = ROOT / 'results/orbit_completion.json'
    output = ROOT / 'results/orbit_completion_audit.json'
    assert not output.exists(), 'Preserve original N47 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-orbit-completion-v1' and report['run_status'].startswith('finished;')
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_cells'] == 688
    assert report['target_key'] is None and report['target_key_sha256'] is None
    assert report['language_fits'] == report['plaintext_equalities_used'] == report['suffix_constraint_calculations'] == 0
    preflight = json.loads((ROOT / 'results/orbit_completion_preflight.json').read_text())
    gates = audit_preflight(preflight)
    dependency = dependency_replay()
    assert preflight['dependency'] == report['dependency'] == dependency
    assert report['capability_gate_passed'] == gates['capability_gate_passed']
    audit = {'schema': 'eyes-orbit-completion-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'preflight': gates, 'dependency': dependency, 'target_status': None,
             'combined_fixed_stride_family_status': 'UNKNOWN', 'control_statuses': [], 'new_tests_verified': 0}
    if not gates['capability_gate_passed']:
        assert report['target'] is None and report['controls'] == [] and report['new_tests'] == report['target_searches'] == 0
        assert report['combined_fixed_stride_family_status'] == 'UNKNOWN'
    else:
        assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
        corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
        assert tuple(len(corpus[name]) for name in prior.NAMES) == prior.LENGTHS and sum(prior.LENGTHS) == 1036
        old_report = json.loads((ROOT / 'results/reserve_stride_classes.json').read_text())
        old_entries = [old_report['target']] + old_report['controls']
        entries, raws = [report['target']] + report['controls'], [corpus] + prior.old.raw_controls(corpus)
        assert len(entries) == len(raws) == 17 and report['target_searches'] == 1
        tests = 0
        for i, (entry, raw, original) in enumerate(zip(entries, raws, old_entries)):
            assert entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(prefix(raw))
            screen = entry['screen']
            assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_top']) == (83, 26, 8, 500000)
            for branch, old_branch in zip(screen['entries'], original['stride2']['entries']):
                assert branch['top'] == old_branch['top']
                if 'selected' in branch:
                    assert branch['selected'] == old_branch['selected'] and branch['all_patterns_sha256'] == old_branch['all_patterns_sha256']
            tests += audit_screen(prefix(raw), screen)
            combined = 'EXCLUDED_FIXED_STRIDE_FAMILY' if screen['status'] == 'EXCLUDED_CLASS2_PREFIX_MODEL' and dependency['other_classes_excluded'] else 'UNKNOWN'
            assert entry['combined_fixed_stride_family_status'] == combined
            if i == 0:
                audit['target_status'] = screen['status']
                audit['combined_fixed_stride_family_status'] = combined
                assert report['combined_fixed_stride_family_status'] == combined
            else:
                assert entry['index'] == i - 1
                audit['control_statuses'].append(screen['status'])
            print('Independent N47 screen verified', i, screen['status'], flush=True)
        assert tests == report['new_tests'] <= 705500000
        audit['new_tests_verified'] = tests
    audit['scope'] = 'Samefixed83reset/nonzerocap26/class2;combinedexclusiononlyifall83topsandpriorclassesproved;notplaintext.'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N47 source/capacity/order-statistic/frozenset/forward/reverse/dependency/budget audit')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
