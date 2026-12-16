"""N47 frozen admission; preserve failed positives and forbid target on failure."""
import copy
import json
import random

import engine
import check
from engine import ROOT, digest, sha, seed, prefix


def gates():
    g = {'capacity': [], 'tiny': [], 'positives': [], 'positive_failures': [], 'transported_renamings': []}
    for i in range(128):
        fixture = check.capacity_fixture(i)
        args = (fixture['richness'], fixture['depth'], sum(1 << p for p in fixture['used']),
                sum(1 << p for p in fixture['union']), fixture['m'], fixture['cap'])
        assert engine.capacity(*args) == (fixture['feasible'], fixture['pair'], fixture['pair_checks'])
        g['capacity'].append(fixture)
    data = engine.tiny_inputs()
    assert data == check.tiny_inputs()
    for i, raw in enumerate(data):
        screen = engine.screen(raw, 5, 2, 4)
        check.audit_screen(raw, screen)
        oracle = []
        for b in screen['entries']:
            if b['status'] == 'REJECTED_TOP_ZERO':
                oracle.append(None)
            else:
                yes = check.prior.tiny_oracle(raw, b['top'], b['selected'])
                assert b['status'] == ('SAT_SUBSET_CAPACITY' if yes else 'UNSAT_SUBSET_CAPACITY')
                oracle.append(yes)
        g['tiny'].append({'index': i, 'raw_sha256': digest(raw), 'oracle': oracle, 'screen': screen})
    prior, seen = check.prior_keys(), set()
    for i in range(16):
        p = engine.sample('positive', i)
        assert p == check.sample('positive', i)
        check.prior.validate_true(p)
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposed = key in prior or key in seen
        seen.add(key)
        pattern = engine.patterns(prefix(p['raw']), p['initial'][0])
        assert pattern == check.patterns(prefix(p['raw']), p['initial'][0])
        # Validate every supplied true-key partial split independently; no q
        # or planted selector position is passed to the search itself.
        labels = [r['token'] for r in pattern['richness']]
        offset = p['initial'].index(labels[0]) - 1
        qs = [(p['initial'].index(c) - 1 - offset) % 82 for c in labels]
        full_rows = engine.source.patterns(prefix(p['raw']), p['initial'][0], 83, 82, 2)['selected']
        union = set()
        for depth, (row, q) in enumerate(zip(full_rows, qs), 1):
            union |= {(d + q) % 82 for d in row['residues']}
            yes, _, _ = check.capacity([r['richness'] for r in pattern['richness']], depth, set(qs[:depth]), union)
            assert yes
        search = engine.solve(pattern['selected'], pattern['richness'])
        check.audit_search(pattern['selected'], pattern['richness'], search)
        if exposed or search['status'] != 'SAT_SUBSET_CAPACITY':
            g['positive_failures'].append(i)
        g['positives'].append({'index': i, 'plant_sha256': digest(p), 'key_sha256': key,
                              'exposed_or_duplicate': exposed, 'prior_key_matches': prior.get(key, []),
                              'raw_coverage': len({c for row in p['raw'].values() for c in row}),
                              'patterns': pattern, 'search': search})
        print('N47 positive', i, search['status'], search['counts']['tests'], flush=True)
    old = json.loads((ROOT / 'results/token_union_preflight.json').read_text())['gates']
    g['reference_budgets'] = {str(limit): engine.source.subset.solve(old['unit_rows'], 4, 2, limit) for limit in (0, 1, 7, 8, 500000)}
    assert g['reference_budgets'] == old['budgets']
    g['reference_bad_witnesses'] = []
    for kind in old['corrupt_witness_negatives']:
        bad = copy.deepcopy(g['reference_budgets']['500000'])
        if kind == 'duplicate_position':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            check.prior.old.witness(old['unit_rows'], bad)
        except AssertionError:
            g['reference_bad_witnesses'].append(kind)
        else:
            raise AssertionError('corrupt reference witness accepted')
    g['budget_screens'] = [engine.screen(data[0], 5, 2, 4, limit) for limit in (0, 1, 7, 8)]
    rows, rich = check.witness_fixture()
    g['witness_fixture'] = engine.solve(rows, rich, 4, 2)
    g['witness_negatives'] = check.witness_negatives(g['witness_fixture'])
    p = engine.sample('positive', 0)
    pattern = g['positives'][0]['patterns']
    for i in range(16):
        rename = random.Random(seed('rename', i)).sample(range(83), 83)
        raw = {name: [rename[c] for c in row] for name, row in prefix(p['raw']).items()}
        all_rows = engine.source.patterns(raw, rename[p['initial'][0]], 83, 82, 2)['selected']
        lookup = {r['token']: r for r in all_rows}
        selected = [{**r, 'token': rename[r['token']]} for r in pattern['selected']]
        rich = [{**r, 'token': rename[r['token']]} for r in pattern['richness']]
        assert all(lookup[r['token']] == r for r in selected)
        assert all(len(lookup[r['token']]['residues']) == r['richness'] for r in rich)
        search = engine.solve(selected, rich)
        check.audit_search(selected, rich, search)
        for field in ('status', 'counts', 'positions', 'union', 'capacity_pair', 'used_parity_counts'):
            assert search[field] == g['positives'][0]['search'][field]
        g['transported_renamings'].append({'index': i, 'raw_sha256': digest(raw), 'selected': selected, 'richness': rich, 'search': search})
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    controls = engine.source.raw_controls(corpus)
    assert controls == check.prior.old.raw_controls(corpus)
    g['control_hashes'] = [digest(raw) for raw in controls]
    g['capability_gate_passed'] = not g['positive_failures']
    return g


def main():
    output = ROOT / 'results/orbit_completion_preflight.json'
    assert not output.exists(), 'Preserve original N47 preflight'
    dependency = check.dependency_replay()
    result = gates()
    report = {'schema': 'eyes-orbit-completion-preflight-v1', 'hashes': check.code_hashes(),
              'dependency': dependency, 'gates': result}
    check.audit_preflight(report)
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('N47 preflight admission:', result['capability_gate_passed'], 'failed positives:', result['positive_failures'])
    print('Preflight SHA256:', sha(output))


if __name__ == '__main__':
    main()
