"""Independent N45 inverse-token/frozenset DFS and subset-proof checker."""
import hashlib
import itertools
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.conditional_gap.check import copy_runs, make_mask

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N45|2026102845|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def patterns(raw, H, n=83, size=8):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO', 'witness': {'panel': name, 'position': 0, 'card': H}}
    tokens = [c for c in range(n) if c != H]
    observed = {c: [] for c in tokens}
    for name, row in raw.items():
        attached = {c: c for c in tokens}
        top = H
        for t, card in enumerate(row):
            assert card != top
            token = next(b for b in attached if attached[b] == card)
            observed[token].append({'panel': name, 'position': t, 'residue': t % (n - 1)})
            attached[token] = top
            top = card
    rows = [{'token': c, 'residues': sorted({e['residue'] for e in observed[c]}),
             'count': len(observed[c]), 'occurrences': observed[c]} for c in tokens]
    rows = sorted(rows, key=lambda row: (-len(row['residues']), -row['count'], row['token']))
    return {'top': H, 'status': 'PATTERNS', 'selected': rows[:min(size, n - 1)], 'all_patterns_sha256': digest(rows)}


class Budget(Exception):
    pass


def enumeration(rows, m=82, cap=26, limit=500000, reverse=False):
    header = {'m': m, 'cap': cap, 'limit': limit, 'patterns_sha256': digest(rows)}
    trace = hashlib.sha256(json.dumps(header, sort_keys=True, separators=(',', ':')).encode())
    width = (m + 7) // 8
    shifted = [[frozenset((d + p) % m for d in row['residues']) for p in range(m)] for row in rows]
    failed = set()
    counts = {'tests': 0, 'calls': 0, 'expanded_states': 0, 'cache_hits': 0, 'used_prunes': 0, 'union_prunes': 0}

    def bits(values):
        return sum(2 ** d for d in values)

    def tick():
        if counts['tests'] == limit:
            trace.update(b'B')
            raise Budget
        counts['tests'] += 1

    def dfs(depth, used, union, path):
        counts['calls'] += 1
        trace.update(b'E' + bytes([depth]) + bits(used).to_bytes(width, 'little') + bits(union).to_bytes(width, 'little'))
        if depth == len(rows):
            trace.update(b'W')
            return path
        signature = (depth, used, union)
        if signature in failed:
            counts['cache_hits'] += 1
            trace.update(b'M')
            return None
        counts['expanded_states'] += 1
        trace.update(b'X')
        order = range(m - 1, -1, -1) if reverse else range(m)
        for p in order:
            tick()
            trace.update(b'T' + bytes([p]))
            if p in used:
                counts['used_prunes'] += 1
                trace.update(b'U')
                continue
            merged = union | shifted[depth][p]
            if len(merged) > cap:
                counts['union_prunes'] += 1
                trace.update(b'P')
                continue
            trace.update(b'C')
            answer = dfs(depth + 1, used | {p}, merged, path + [p])
            if answer is not None:
                return answer
        failed.add(signature)
        trace.update(b'F')
        return None

    positions = None
    try:
        tick()
        root = shifted[0][0]
        trace.update(b'R' + bits(root).to_bytes(width, 'little'))
        if len(root) > cap:
            counts['union_prunes'] += 1
            trace.update(b'P')
        else:
            positions = dfs(1, frozenset({0}), root, [0])
        status = 'SAT_SUBSET' if positions is not None else 'UNSAT_SUBSET'
    except Budget:
        status = 'UNKNOWN_BUDGET'
    union = sorted({(d + p) % m for row, p in zip(rows, positions) for d in row['residues']}) if positions is not None else None
    states = sorted([[depth, bits(used), bits(covered)] for depth, used, covered in failed])
    return {'status': status, **header, 'counts': counts, 'positions': positions, 'union': union,
            'failed_states': len(failed), 'failed_states_sha256': digest(states), 'search_sha256': trace.hexdigest()}


def witness(rows, result):
    p = result['positions']
    assert p is not None and len(p) == len(rows) and p[0] == 0
    assert len(set(p)) == len(p) and all(0 <= value < result['m'] for value in p)
    union = {(d + value) % result['m'] for row, value in zip(rows, p) for d in row['residues']}
    assert len(union) <= result['cap'] and result['union'] == sorted(union)


def audit_search(rows, stored):
    assert stored['counts']['tests'] <= stored['limit']
    expected = enumeration(rows, stored['m'], stored['cap'], stored['limit'])
    assert stored == expected
    if stored['status'] == 'SAT_SUBSET':
        witness(rows, stored)
    if stored['status'] == 'UNSAT_SUBSET':
        backwards = enumeration(rows, stored['m'], stored['cap'], stored['limit'], True)
        assert backwards['status'] == 'UNSAT_SUBSET'
        assert backwards['counts'] == stored['counts']
        assert backwards['failed_states_sha256'] == stored['failed_states_sha256']
    return stored['counts']['tests']


def audit_screen(raw, screen):
    n, cap, size, limit = (screen[k] for k in ('n', 'cap', 'subset_size', 'limit_per_top'))
    assert len(screen['entries']) == screen['visited_tops'] == n
    total = 0
    for H, entry in enumerate(screen['entries']):
        expected = patterns(raw, H, n, size)
        if expected['status'] == 'REJECTED_TOP_ZERO':
            assert entry == expected
        else:
            assert entry['top'] == H and entry['selected'] == expected['selected']
            assert entry['all_patterns_sha256'] == expected['all_patterns_sha256']
            assert entry['status'] == entry['search']['status']
            assert entry['search']['m'] == n - 1 and entry['search']['cap'] == cap and entry['search']['limit'] == limit
            total += audit_search(expected['selected'], entry['search'])
    refuted = all(e['status'] in ('REJECTED_TOP_ZERO', 'UNSAT_SUBSET') for e in screen['entries'])
    assert screen['status'] == ('EXCLUDED_FROZEN_PREFIX_MODEL' if refuted else 'UNKNOWN_FULL_MODEL')
    assert screen['tests'] == total
    return total


def oracle(rows, m=4, cap=2):
    for q in itertools.permutations(range(m), len(rows)):
        if q[0] == 0 and len({(d + p) % m for row, p in zip(rows, q) for d in row['residues']}) <= cap:
            return True
    return False


def physical(codes, initial):
    n = len(initial)
    positions, raw = [initial.index(c) for c in range(n)], []
    for h in codes:
        chosen, top = positions.index(h), positions.index(0)
        positions[chosen], positions[top] = 0, h
        raw.append(chosen)
        positions = [0 if p == 0 else 1 + p % (n - 1) for p in positions]
    return raw


def tiny_inputs():
    rng, result = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            initial = rng.sample(range(5), 5)
            active = rng.sample(range(1, 5), 2)
            codes = {str(j): [rng.choice(active) for _ in range(12)] for j in range(3)}
            raw = {name: physical(row, initial) for name, row in codes.items()}
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        result.append(raw)
    return result


def positive(i):
    rng = random.Random(seed('positive', i))
    initial = rng.sample(range(83), 83)
    active = rng.sample(range(1, 83), 26)
    codes = {name: [rng.choice(active) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
    raw = {name: physical(row, initial) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'selectors': active, 'codes': codes, 'raw': raw}


def validate_true(p):
    initial, active = p['initial'], p['selectors']
    H, m = initial[0], len(initial) - 1
    for name, row in p['raw'].items():
        attached = {c: c for c in range(m + 1) if c != H}
        top = H
        for t, c in enumerate(row):
            token = next(b for b in attached if attached[b] == c)
            required = 1 + (initial.index(token) - 1 + t) % m
            assert required == p['codes'][name][t] and required in active
            attached[token], top = top, c


def raw_controls(corpus):
    fixed = make_mask(corpus, copy_runs(corpus))
    report = json.loads((ROOT / 'results/joint_reserve_language.json').read_text())
    output = []
    for j in range(16):
        value = hashlib.sha256(f'N44|2026102844|raw-control|{j}|None'.encode()).digest()
        rng, raw = random.Random(int.from_bytes(value[:4], 'big') & 2147483647), {}
        all_pairs = []
        for name in NAMES:
            row = corpus[name]
            cut = 2 * len(row) // 3
            frozen = {row[t] for t in fixed[name]}
            groups = defaultdict(list)
            for c in range(83):
                if c not in frozen:
                    groups[row[:cut].count(c), row[cut:].count(c)].append(c)
            mapping = list(range(83))
            for _, members in sorted(groups.items()):
                images = rng.sample(members, len(members))
                for c, image in zip(members, images):
                    mapping[c] = image
            raw[name] = [mapping[c] for c in row]
            assert Counter(row[:cut]) == Counter(raw[name][:cut]) and Counter(row[cut:]) == Counter(raw[name][cut:])
            assert all(row[t] == raw[name][t] for t in fixed[name])
            assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
            pairs = set(zip(row, raw[name]))
            assert len(pairs) == len(set(row)) == len(set(raw[name]))
            all_pairs.extend(pairs)
        assert digest(raw) == report['raw_control_metadata'][j]['raw_sha256']
        assert any(a != b for a, b in all_pairs)
        assert any(len({b for aa, b in all_pairs if aa == a}) > 1 for a in range(83))
        output.append(raw)
    return output


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def prior_keys():
    prior = {}
    for name in ('reserve_assignment', 'unknown_top'):
        for p in json.loads((ROOT / f'results/{name}.json').read_text())['plants']:
            if 'planted_key_sha256' in p:
                prior.setdefault(p['planted_key_sha256'], []).append([name, p['index']])
    for p in json.loads((ROOT / 'results/joint_reserve_language.json').read_text())['new_key_exposure_check']:
        prior.setdefault(p['key_sha256'], []).append(['joint_reserve_language', p['index']])
    return prior


def code_hashes():
    here = ROOT / 'experiments/token_union'
    paths = list(here.glob('*.py')) + [here / 'PROTOCOL.md', ROOT / 'data/corpus.json', ROOT / 'data/relations.json']
    paths += [ROOT / 'experiments/conditional_gap' / name for name in ('check.py', 'contexts.json', 'resources/analytical_overview.txt')]
    paths += [ROOT / 'results' / name for name in ('conditional_gap.json', 'reserve_assignment.json', 'unknown_top.json',
              'joint_reserve_language.json', 'joint_reserve_language_audit.json')]
    return {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in sorted(set(paths))}


def audit_preflight(report):
    assert report['schema'] == 'eyes-token-union-preflight-v1'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    gates = report['gates']
    data = tiny_inputs()
    assert len(gates['tiny']) == 64
    tiny_tests = 0
    for i, (raw, entry) in enumerate(zip(data, gates['tiny'])):
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        screen = entry['screen']
        assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_top']) == (5, 2, 4, 500000)
        tiny_tests += audit_screen(raw, screen)
        expected_oracle = []
        for branch in screen['entries']:
            if branch['status'] == 'REJECTED_TOP_ZERO':
                expected_oracle.append(None)
            else:
                feasible = oracle(branch['selected'])
                assert branch['status'] == ('SAT_SUBSET' if feasible else 'UNSAT_SUBSET')
                expected_oracle.append(feasible)
        assert entry['oracle'] == expected_oracle
    assert len(gates['positives']) == 16
    prior, seen, failures = prior_keys(), set(), []
    positive_tests = 0
    for i, entry in enumerate(gates['positives']):
        p = positive(i)
        validate_true(p)
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposed = key in prior or key in seen
        assert entry['index'] == i and entry['key_sha256'] == key and entry['prior_key_matches'] == prior.get(key, [])
        assert entry['exposed_or_duplicate'] == exposed
        seen.add(key)
        assert entry['raw_sha256'] == digest(p['raw']) and entry['codes_sha256'] == digest(p['codes'])
        assert entry['prefix_sha256'] == digest(prefix(p['raw']))
        assert entry['raw_coverage'] == len({c for row in p['raw'].values() for c in row})
        expected = patterns(prefix(p['raw']), p['initial'][0])
        assert entry['patterns'] == expected
        positive_tests += audit_search(expected['selected'], entry['search'])
        if exposed or entry['search']['status'] != 'SAT_SUBSET':
            failures.append(i)
    assert gates['positive_failures'] == failures and gates['capability_gate_passed'] == (not failures)
    rows = [{'token': 0, 'residues': [0]}, {'token': 1, 'residues': [0, 1]}, {'token': 2, 'residues': [1]}]
    assert gates['unit_rows'] == rows and set(gates['budgets']) == {'0', '1', '7', '8', '500000'}
    for key, stored in gates['budgets'].items():
        assert (stored['m'], stored['cap'], stored['limit']) == (4, 2, int(key))
        audit_search(rows, stored)
    assert all(gates['budgets'][str(limit)]['status'] == 'UNKNOWN_BUDGET' for limit in (0, 1, 7))
    assert gates['budgets']['8']['status'] == 'SAT_SUBSET' and gates['budgets']['8']['counts']['tests'] == 8
    assert gates['corrupt_witness_negatives'] == ['duplicate_position', 'wrong_union', 'over_cap_union']
    for kind in gates['corrupt_witness_negatives']:
        bad = json.loads(json.dumps(gates['budgets']['500000']))
        if kind == 'duplicate_position':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            witness(rows, bad)
        except AssertionError:
            pass
        else:
            raise AssertionError('invalid subset witness accepted')
    single = gates['single_row_negative']
    audit_search([{'token': 0, 'residues': [0, 1, 2]}], single)
    assert single['status'] == 'UNSAT_SUBSET' and single['counts']['tests'] == 1
    assert len(gates['transported_renamings']) == 16
    p = positive(0)
    selected = gates['positives'][0]['patterns']['selected']
    for i, entry in enumerate(gates['transported_renamings']):
        rename = random.Random(seed('rename', i)).sample(range(83), 83)
        raw = {name: [rename[c] for c in row] for name, row in prefix(p['raw']).items()}
        expected = patterns(raw, rename[p['initial'][0]], 83, 82)
        lookup = {row['token']: row for row in expected['selected']}
        transported = [{**row, 'token': rename[row['token']]} for row in selected]
        assert all(lookup[row['token']] == row for row in transported)
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw) and entry['transported_patterns'] == transported
        audit_search(transported, entry['search'])
        old = gates['positives'][0]['search']
        assert entry['search']['status'] == old['status'] and entry['search']['counts'] == old['counts']
        assert entry['search']['positions'] == old['positions'] and entry['search']['union'] == old['union']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert gates['raw_control_hashes'] == [digest(raw) for raw in raw_controls(corpus)]
    return {'tiny_cases': 64, 'tiny_tops': 320, 'tiny_tests': tiny_tests, 'full_positive_subsets': 16,
            'positive_tests': positive_tests, 'positive_failures': failures,
            'budget_limits_checked': [0, 1, 7, 8, 500000], 'corrupt_witness_negatives': 3,
            'transported_renamings': 16, 'raw_controls_regenerated': 16}


def main():
    path = ROOT / 'results/token_union.json'
    output = ROOT / 'results/token_union_audit.json'
    assert not output.exists(), 'Preserve original N45 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-token-union-v1' and report['run_status'] == 'finished;independent audit pending'
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_cells'] == 688
    assert report['suffix_calculations'] == report['key_fits'] == report['language_fits'] == report['plaintext_equalities_used'] == 0
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sha(ROOT / 'results/joint_reserve_language.json') == '17d152eb9e0fbd85aec1bd332c23eb8690794eee4de29f0434f822061ff8a069'
    assert sha(ROOT / 'results/joint_reserve_language_audit.json') == '4954cf3cede0ffb32ad79ddd8ffd8f8ea9b2271d861d554d30fb627f3ff57d09'
    preflight = json.loads((ROOT / 'results/token_union_preflight.json').read_text())
    preflight_summary = audit_preflight(preflight)
    assert preflight['gates']['capability_gate_passed']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    target = report['target']
    assert (target['n'], target['cap'], target['subset_size'], target['limit_per_top']) == (83, 26, 8, 500000)
    total = audit_screen(prefix(corpus), target)
    audit = {'schema': 'eyes-token-union-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'preflight': preflight_summary, 'target_status': target['status'], 'controls': [],
             'scope': 'Onlyfrozencommon83deck/nonzerocap26/swap-top+reserve82cycle+1/prefix;notplaintextorbroaderdeckexclusion.'}
    print('Independent N45 target proof verified:', target['status'], flush=True)
    controls = raw_controls(corpus)
    assert len(report['controls']) == 16
    for i, (raw, entry) in enumerate(zip(controls, report['controls'])):
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(prefix(raw))
        screen = entry['screen']
        assert (screen['n'], screen['cap'], screen['subset_size'], screen['limit_per_top']) == (83, 26, 8, 500000)
        total += audit_screen(prefix(raw), screen)
        audit['controls'].append({'index': i, 'status': screen['status'], 'tests': screen['tests']})
        print('Independent N45 control proof verified', i, screen['status'], flush=True)
    assert report['tests'] == total <= 705500000
    audit['position_tests_verified'] = total
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS:N45exactsource/pattern/witness/forwarddigest/reverseUNSAT/counter/control verification')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
