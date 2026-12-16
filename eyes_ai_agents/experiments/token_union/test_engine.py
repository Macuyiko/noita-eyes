"""N45 exact tiny oracles/known positives/budgets/witness/invariance preflight."""
import copy
import json
import random
from pathlib import Path

import engine
import check
from inputs import ROOT, seed, sha, digest, prefix, positive, tiny_inputs, raw_controls


def prior_keys():
    prior = {}
    for name in ('reserve_assignment', 'unknown_top'):
        for p in json.loads((ROOT / f'results/{name}.json').read_text())['plants']:
            if 'planted_key_sha256' in p:
                prior.setdefault(p['planted_key_sha256'], []).append([name, p['index']])
    for p in json.loads((ROOT / 'results/joint_reserve_language.json').read_text())['new_key_exposure_check']:
        prior.setdefault(p['key_sha256'], []).append(['joint_reserve_language', p['index']])
    return prior


def unit_rows():
    return [{'token': 0, 'residues': [0]}, {'token': 1, 'residues': [0, 1]}, {'token': 2, 'residues': [1]}]


def gates():
    data = tiny_inputs()
    assert data == check.tiny_inputs()
    tiny = []
    for i, raw in enumerate(data):
        screen = engine.screen(raw, 5, 2, 4, 500000)
        check.audit_screen(raw, screen)
        oracle = []
        for entry in screen['entries']:
            if entry['status'] == 'REJECTED_TOP_ZERO':
                oracle.append(None)
            else:
                feasible = check.oracle(entry['selected'])
                assert entry['status'] == ('SAT_SUBSET' if feasible else 'UNSAT_SUBSET')
                oracle.append(feasible)
        tiny.append({'index': i, 'raw_sha256': digest(raw), 'oracle': oracle, 'screen': screen})
    prior, seen, positives, failures = prior_keys(), set(), [], []
    for i in range(16):
        p = positive(i)
        assert p == check.positive(i)
        check.validate_true(p)
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposed = key in prior or key in seen
        seen.add(key)
        patterns = engine.patterns(prefix(p['raw']), p['initial'][0])
        assert patterns == check.patterns(prefix(p['raw']), p['initial'][0])
        result = engine.solve(patterns['selected'])
        check.audit_search(patterns['selected'], result)
        if result['status'] != 'SAT_SUBSET' or exposed:
            failures.append(i)
        positives.append({'index': i, 'key_sha256': key, 'prior_key_matches': prior.get(key, []),
                          'exposed_or_duplicate': exposed, 'raw_sha256': digest(p['raw']),
                          'codes_sha256': digest(p['codes']), 'prefix_sha256': digest(prefix(p['raw'])),
                          'raw_coverage': len({c for row in p['raw'].values() for c in row}),
                          'patterns': patterns, 'search': result})
    rows = unit_rows()
    budgets = {str(limit): engine.solve(rows, 4, 2, limit) for limit in (0, 1, 7, 8, 500000)}
    for limit, result in budgets.items():
        check.audit_search(rows, result)
        assert result['counts']['tests'] <= int(limit)
    assert all(budgets[str(limit)]['status'] == 'UNKNOWN_BUDGET' for limit in (0, 1, 7))
    assert budgets['8']['status'] == 'SAT_SUBSET' and budgets['8']['counts']['tests'] == 8
    corrupt = []
    for kind in ('duplicate_position', 'wrong_union', 'over_cap_union'):
        bad = copy.deepcopy(budgets['500000'])
        if kind == 'duplicate_position':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            check.witness(rows, bad)
        except AssertionError:
            corrupt.append(kind)
        else:
            raise AssertionError('corrupted subset witness accepted')
    single = engine.solve([{'token': 0, 'residues': [0, 1, 2]}], 4, 2, 1)
    check.audit_search([{'token': 0, 'residues': [0, 1, 2]}], single)
    assert single['status'] == 'UNSAT_SUBSET' and single['counts']['tests'] == 1
    p = positive(0)
    selected = positives[0]['patterns']['selected']
    renamed = []
    for i in range(16):
        rename = random.Random(seed('rename', i)).sample(range(83), 83)
        raw = {name: [rename[c] for c in row] for name, row in prefix(p['raw']).items()}
        actual = engine.patterns(raw, rename[p['initial'][0]], 83, 82)
        lookup = {r['token']: r for r in actual['selected']}
        transported = []
        for old in selected:
            expected = {**old, 'token': rename[old['token']]}
            assert lookup[expected['token']] == expected
            transported.append(expected)
        result = engine.solve(transported)
        check.audit_search(transported, result)
        original = positives[0]['search']
        assert result['status'] == original['status'] and result['counts'] == original['counts']
        assert result['positions'] == original['positions'] and result['union'] == original['union']
        renamed.append({'index': i, 'raw_sha256': digest(raw), 'transported_patterns': transported, 'search': result})
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    controls = raw_controls(corpus)
    assert controls == check.raw_controls(corpus)
    return {'tiny': tiny, 'positives': positives, 'positive_failures': failures,
            'unit_rows': rows, 'budgets': budgets, 'corrupt_witness_negatives': corrupt,
            'single_row_negative': single, 'transported_renamings': renamed,
            'raw_control_hashes': [digest(raw) for raw in controls],
            'capability_gate_passed': not failures}


def main():
    path = ROOT / 'results/token_union_preflight.json'
    assert not path.exists(), 'Preserve original N45 preflight'
    result = gates()
    report = {'schema': 'eyes-token-union-preflight-v1', 'gates': result, 'hashes': check.code_hashes()}
    check.audit_preflight(report)
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('N45preflight capability:', result['capability_gate_passed'], 'positive failures:', result['positive_failures'])
    print('Preflight SHA256:', sha(path))


if __name__ == '__main__':
    main()
