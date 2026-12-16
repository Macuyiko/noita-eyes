"""N46 frozen conjugacy/orbit/tiny/original-budget/fresh-positive preflight."""
import copy
import json
import math
import random

import engine
import check
from engine import ROOT, seed, digest, sha, prefix


def gates():
    result = {'classes': engine.classes(), 'conjugacy': [], 'orbit': [], 'boundaries': [], 'tiny': [],
              'positives': [], 'positive_failures': [], 'transported_renamings': []}
    assert result['classes'] == check.classes()
    for i in range(64):
        n = 5 if i % 2 == 0 else 7
        p = engine.sample('conjugacy', i, n, None, 3, {'0': 25, '1': 25})
        assert p == check.sample('conjugacy', i, n, None, 3, {'0': 25, '1': 25})
        check.validate_true(p)
        transformed = []
        for u in range(n - 1):
            if math.gcd(u, n - 1) != 1:
                continue
            initial, codes = engine.transform(p['initial'], p['codes'], u)
            s = u * p['stride'] % (n - 1)
            raw = {name: engine.encode(row, initial, s) for name, row in codes.items()}
            assert raw == p['raw']
            transformed.append({'unit': u, 'stride': s, 'initial_sha256': digest(initial),
                                'codes_sha256': digest(codes), 'raw_sha256': digest(raw)})
        coverage = engine.coverage(p['raw'], p['stride'], n, 3)
        assert coverage['distinct_labels'] <= coverage['bound']
        entry = {'index': i, 'plant_sha256': digest(p), 'transforms': transformed, 'coverage': coverage}
        assert entry == check.conjugacy_fixture(i)
        result['conjugacy'].append(entry)
        p = engine.sample('orbit', i, stride=(0, 1, 2, 41)[i % 4])
        assert p == check.sample('orbit', i, stride=p['stride'])
        check.validate_true(p)
        result['orbit'].append({'index': i, 'plant_sha256': digest(p), 'coverage': engine.coverage(p['raw'], p['stride'])})
    for s in (0, 41):
        codes = list(range(1, 27)) + [1] if s == 0 else [h for h in range(1, 27) for _ in range(2)] + [1]
        raw = engine.encode(codes, list(range(83)), s)
        absent = min(set(range(83)) - set(raw))
        entry = {'stride': s, 'raw': raw, 'appended_card': absent, 'boundary': engine.coverage({'fixture': raw}, s),
                 'over_boundary': engine.coverage({'fixture': raw + [absent]}, s)}
        assert entry == check.boundary_fixture(s)
        result['boundaries'].append(entry)
    data = engine.tiny_inputs()
    assert data == check.tiny_inputs()
    for i, raw in enumerate(data):
        screen = engine.screen(raw, 5, 2, 4)
        check.audit_screen(raw, screen)
        oracle = []
        for entry in screen['entries']:
            if entry['status'] == 'REJECTED_TOP_ZERO':
                oracle.append(None)
            else:
                feasible = check.tiny_oracle(raw, entry['top'], entry['selected'])
                assert entry['status'] == ('SAT_SUBSET' if feasible else 'UNSAT_SUBSET')
                oracle.append(feasible)
        result['tiny'].append({'index': i, 'raw_sha256': digest(raw), 'oracle': oracle, 'screen': screen})
    seen, prior = set(), check.prior_keys()
    for i in range(16):
        p = engine.sample('positive', i)
        assert p == check.sample('positive', i)
        check.validate_true(p)
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        exposed = key in prior or key in seen
        seen.add(key)
        patterns = engine.patterns(prefix(p['raw']), p['initial'][0])
        assert patterns == check.patterns(prefix(p['raw']), p['initial'][0])
        search = engine.solve(patterns['selected'])
        check.old.audit_search(patterns['selected'], search)
        result['positives'].append({'index': i, 'plant_sha256': digest(p), 'key_sha256': key,
                                    'prior_key_matches': prior.get(key, []), 'exposed_or_duplicate': exposed,
                                    'raw_coverage': len({c for row in p['raw'].values() for c in row}),
                                    'patterns': patterns, 'search': search})
        if exposed or search['status'] != 'SAT_SUBSET':
            result['positive_failures'].append(i)
        print('Class2 positive', i, search['status'], search['counts']['tests'], flush=True)
    original = json.loads((ROOT / 'results/token_union_preflight.json').read_text())
    rows = original['gates']['unit_rows']
    result['budgets'] = {str(limit): engine.solve(rows, 4, 2, limit) for limit in (0, 1, 7, 8, 500000)}
    assert result['budgets'] == original['gates']['budgets']
    result['corrupt_witness_negatives'] = []
    for kind in original['gates']['corrupt_witness_negatives']:
        bad = copy.deepcopy(result['budgets']['500000'])
        if kind == 'duplicate_position':
            bad['positions'][1] = 0
        elif kind == 'wrong_union':
            bad['union'] = []
        else:
            bad['positions'], bad['union'] = [0, 1, 2], [0, 1, 2, 3]
        try:
            check.old.witness(rows, bad)
        except AssertionError:
            result['corrupt_witness_negatives'].append(kind)
        else:
            raise AssertionError('corrupt witness accepted')
    result['wrapper_budget_screens'] = [engine.screen(data[0], 5, 2, 4, limit) for limit in (0, 1, 7, 8)]
    p = engine.sample('positive', 0)
    selected = result['positives'][0]['patterns']['selected']
    for i in range(16):
        rename = random.Random(seed('rename', i)).sample(range(83), 83)
        raw = {name: [rename[c] for c in row] for name, row in prefix(p['raw']).items()}
        lookup = {r['token']: r for r in engine.patterns(raw, rename[p['initial'][0]], 83, 82)['selected']}
        transported = [{**r, 'token': rename[r['token']]} for r in selected]
        assert all(lookup[r['token']] == r for r in transported)
        search = engine.solve(transported)
        check.old.audit_search(transported, search)
        for field in ('status', 'counts', 'positions', 'union'):
            assert search[field] == result['positives'][0]['search'][field]
        result['transported_renamings'].append({'index': i, 'raw_sha256': digest(raw),
                                               'transported_patterns': transported, 'search': search})
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    controls = engine.raw_controls(corpus)
    assert controls == check.old.raw_controls(corpus)
    result['raw_control_hashes'] = [digest(raw) for raw in controls]
    result['capability_gate_passed'] = not result['positive_failures']
    return result


def main():
    output = ROOT / 'results/reserve_stride_classes_preflight.json'
    assert not output.exists(), 'Preserve original N46 preflight'
    result = gates()
    report = {'schema': 'eyes-reserve-stride-preflight-v1', 'gates': result, 'hashes': check.code_hashes()}
    check.audit_preflight(report)
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('N46 preflight admission:', result['capability_gate_passed'], 'failed positives:', result['positive_failures'])
    print('Preflight SHA256:', sha(output))


if __name__ == '__main__':
    main()
