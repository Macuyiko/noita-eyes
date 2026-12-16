"""N48 preregistered exhaustive scope/mechanics and fresh subset admission."""
import copy
import itertools
import json
import random

import engine
import check
from engine import ROOT, digest, sha, prefix, seed


def conjugacy():
    summaries = []
    for n in range(4, 10):
        cases = []
        canonical = engine.base(n)
        for fixed in range(1, n):
            reserve = [p for p in range(1, n) if p != fixed]
            start, rest = reserve[0], reserve[1:]
            for tail in itertools.permutations(rest):
                cycle = [start] + list(tail)
                mapping = [0, fixed] + cycle
                P = [None] * n
                P[0], P[fixed] = 0, fixed
                for a, b in zip(cycle, cycle[1:] + cycle[:1]):
                    P[a] = b
                for p in range(n):
                    assert mapping[canonical[p]] == P[mapping[p]]
                    for h in range(1, n):
                        swap = h if p == 0 else 0 if p == h else p
                        swap_image = mapping[h] if mapping[p] == 0 else 0 if mapping[p] == mapping[h] else mapping[p]
                        assert mapping[swap] == swap_image
                cases.append(P)
        assert len({tuple(p) for p in cases}) == len(cases)
        summaries.append({'n': n, 'bases': len(cases), 'base_images': len(cases) * n,
                          'swap_images': len(cases) * n * (n - 1), 'bases_sha256': digest(sorted(cases))})
    assert summaries == check.conjugacy()
    return summaries


def gates():
    g = {'conjugacy': conjugacy(), 'mechanics': [], 'tiny': [], 'positives': [],
         'positive_failures': [], 'key_exposure': [], 'transported_renamings': []}
    for i in range(64):
        n = 5 if i % 2 == 0 else 7
        p = engine.sample('mechanics', i, n, 3, {'0': 25, '1': 25})
        assert p == check.sample('mechanics', i, n, 3, {'0': 25, '1': 25})
        check.validate_true(p)
        g['mechanics'].append({'index': i, 'plant_sha256': digest(p), 'base_sha256': digest(p['base'])})
    data = engine.tiny_inputs()
    assert data == check.tiny_inputs()
    for i, raw in enumerate(data):
        screen = engine.screen(raw, 5, 2, 3)
        check.audit_screen(raw, screen)
        oracles = []
        for b in screen['entries']:
            values = []
            if b['status'] != 'REJECTED_TOP_ZERO':
                for group in b['groups']:
                    for member in group['members']:
                        yes = check.oracle(raw, b['top'], member['fixed_token'], group['selected'])
                        assert group['status'] == ('SAT_SUBSET' if yes else 'UNSAT_SUBSET')
                        values.append({'fixed_token': member['fixed_token'], 'feasible': yes})
            oracles.append(sorted(values, key=lambda e: e['fixed_token']) if values else None)
        g['tiny'].append({'index': i, 'raw_sha256': digest(raw), 'screen': screen, 'oracle': oracles})
    plants = [engine.sample('positive', i, stationary_active=True) for i in range(16)]
    assert plants == [check.sample('positive', i, stationary_active=True) for i in range(16)]
    prior, seen = check.prior_keys(), set()
    for i, p in enumerate(plants):
        pair = digest({'initial': p['initial'], 'selectors': p['selectors']})
        g['key_exposure'].append({'index': i, 'pair_sha256': pair, 'prior_matches': prior.get(pair, []),
                                  'duplicate_new': pair in seen, 'exposed': pair in seen or pair in prior})
        seen.add(pair)
    for i, (p, exposure) in enumerate(zip(plants, g['key_exposure'])):
        check.validate_true(p)
        metadata = {'index': i, 'plant_sha256': digest(p), 'base_sha256': digest(p['base']),
                    'key_sha256': digest({'initial': p['initial'], 'selectors': p['selectors'], 'base': p['base']}),
                    'raw_coverage': len({c for row in p['raw'].values() for c in row})}
        if exposure['exposed']:
            metadata.update({'status': 'UNKNOWN_EXPOSED_KEY', 'entry': None})
            g['positive_failures'].append(i)
        else:
            H, f = p['initial'][:2]
            grouped = engine.groups(prefix(p['raw']), H)
            assert grouped == check.groups(prefix(p['raw']), H)
            entry = engine.screen_top(prefix(p['raw']), H)
            check.audit_top(prefix(p['raw']), entry, H)
            containing = next(j for j, group in enumerate(entry['groups']) if f in [m['fixed_token'] for m in group['members']])
            status = entry['groups'][containing]['status']
            metadata.update({'entry': entry, 'true_group': containing, 'status': status})
            if status != 'SAT_SUBSET':
                g['positive_failures'].append(i)
            print('N48 positive', i, 'groups', len(entry['groups']), 'true-f group', status,
                  'true-group tests', entry['groups'][containing]['search']['counts']['tests'], flush=True)
        g['positives'].append(metadata)
    old = json.loads((ROOT / 'results/token_union_preflight.json').read_text())['gates']
    g['reference_budgets'] = {str(limit): engine.subset.solve(old['unit_rows'], 4, 2, limit) for limit in (0, 1, 7, 8, 500000)}
    assert g['reference_budgets'] == old['budgets']
    g['bad_witnesses'] = []
    for kind in ('duplicate_q', 'wrong_union', 'over_cap'):
        bad = copy.deepcopy(old['budgets']['500000'])
        if kind == 'duplicate_q':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            check.old.witness(old['unit_rows'], bad)
        except AssertionError:
            g['bad_witnesses'].append(kind)
        else:
            raise AssertionError('bad witness accepted')
    g['budget_screens'] = [engine.screen(data[0], 5, 2, 3, limit) for limit in (0, 1, 7, 8)]
    fixture = next(e for e in g['tiny'][0]['screen']['entries'] if e['status'] != 'REJECTED_TOP_ZERO')
    g['scope_negatives'] = check.scope_negatives(data[0], fixture, fixture['top'])
    if not g['key_exposure'][0]['exposed']:
        p = plants[0]
        H, f = p['initial'][:2]
        group = g['positives'][0]['entry']['groups'][g['positives'][0]['true_group']]
        for i in range(16):
            rename = random.Random(seed('rename', i)).sample(range(83), 83)
            raw = {name: [rename[c] for c in row] for name, row in prefix(p['raw']).items()}
            selected = [{**r, 'token': rename[r['token']]} for r in group['selected']]
            members = [{**m, 'fixed_token': rename[m['fixed_token']]} for m in group['members']]
            lookup = {r['token']: r for r in check.all_rows(raw, rename[H])}
            assert all(lookup[r['token']] == r for r in selected)
            search = engine.subset.solve(selected, 81, group['cyclic_cap'])
            check.old.audit_search(selected, search)
            for field in ('status', 'counts', 'positions', 'union'):
                assert search[field] == group['search'][field]
            g['transported_renamings'].append({'index': i, 'raw_sha256': digest(raw), 'top': rename[H],
                                             'true_fixed_token': rename[f], 'selected': selected, 'members': members,
                                             'cyclic_cap': group['cyclic_cap'], 'search': search})
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    controls = engine.raw_controls(corpus)
    assert controls == check.old.raw_controls(corpus)
    g['control_hashes'] = [digest(raw) for raw in controls]
    g['capability_gate_passed'] = not g['positive_failures']
    return g


def main():
    output = ROOT / 'results/static_reserve_point_preflight.json'
    assert not output.exists(), 'Preserve original N48 preflight'
    dependencies = check.dependency_bindings()
    result = gates()
    report = {'schema': 'eyes-static-reserve-preflight-v1', 'dependencies': dependencies,
              'hashes': check.code_hashes(), 'gates': result}
    check.audit_preflight(report)
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('N48 preflight admission:', result['capability_gate_passed'], 'failed positives:', result['positive_failures'])
    print('Preflight SHA256:', sha(output))


if __name__ == '__main__':
    main()
