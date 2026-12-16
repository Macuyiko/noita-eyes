"""N44 preregistered preflight; no full calibration/Noita fits here."""
import copy
import json
import math
import random
from pathlib import Path

import numpy as np

import pipeline
import controls
import check
from inputs import ROOT, seed, digest, sha, source, plant, overlap_check, encode
from experiments.witness_letters import run as legacy

HERE = Path(__file__).resolve().parent


def mechanics_fixture(i):
    rng = random.Random(seed('preflight-mechanics', i))
    n = 5 if i % 2 == 0 else 7
    initial = rng.sample(range(n), n)
    active = rng.sample(range(1, n), 3)
    selectors = {str(j): [rng.choice(active) for _ in range(size)] for j, size in enumerate((17, 19))}
    raw = {name: encode(row, initial) for name, row in selectors.items()}
    labels = [c for c in range(n) if c != initial[0]]
    origin = initial.index(labels[0]) - 1
    best = {'q': [(initial.index(c) - 1 - origin) % (n - 1) for c in labels],
            'mask': sorted((h - 1 - origin) % (n - 1) for h in active)}
    return raw, initial[0], best, n


def masked_fixture(i):
    rng = random.Random(seed('preflight-masked', i))
    rows = {}
    for j, size in enumerate((17, 19, 23)):
        cut = 2 * size // 3
        rows[str(j)] = [rng.randrange(20) for _ in range(cut)] + [rng.randrange(-1, 26) for _ in range(size - cut)]
    seen = sorted({c for row in rows.values() for c in row[:2 * len(row) // 3]})
    if i == 0:
        for row in rows.values():
            for t in range(2 * len(row) // 3, len(row)):
                row[t] = seen[t % len(seen)]
    mapping = rng.sample(range(26), 26)
    own = {name: [c in seen for c in row] for name, row in rows.items()}
    mask = {name: [good and rng.random() < .7 for good in flags] for name, flags in own.items()}
    if i == 0:
        mask = own
    elif i == 1:
        mask = {name: [False] * len(row) for name, row in rows.items()}
    return {'symbol_rows': rows, 'seen_ids': seen, 'supported': own}, mapping, mask


def unknown_fixture(i):
    rng = random.Random(seed('preflight-unknown', i))
    rows = {}
    for j, size in enumerate((15, 17, 19)):
        cut = 2 * size // 3
        rows[str(j)] = [rng.randrange(4) for _ in range(cut)] + [9 if t % 2 == 0 else -1 for t in range(size - cut)]
    return {'symbol_rows': rows, 'seen_ids': sorted({c for row in rows.values() for c in row[:2 * len(row) // 3]})}, rng.sample(range(26), 26)


def control_fixture(i):
    rng, result = random.Random(seed('preflight-controls', i)), []
    for H in range(3):
        initial = [H] + rng.sample([c for c in range(83) if c != H], 82)
        active = rng.sample(range(1, 83), 26)
        ids = {}
        for j, size in enumerate((27, 29, 31)):
            cut = 2 * size // 3
            ids[str(j)] = [rng.randrange(20) for _ in range(cut)] + [rng.randrange(26) for _ in range(size - cut)]
        selectors = {name: [active[c] for c in row] for name, row in ids.items()}
        outside = min(set(range(1, 83)) - set(active))
        for name, row in selectors.items():
            row[2 * len(row) // 3] = outside
        raw = {name: encode(row, initial) for name, row in selectors.items()}
        labels = [c for c in range(83) if c != H]
        origin = initial.index(labels[0]) - 1
        best = {'q': [(initial.index(c) - 1 - origin) % 82 for c in labels],
                'mask': sorted((h - 1 - origin) % 82 for h in active)}
        result.append(pipeline.view(raw, H, best))
    return result


def gates():
    language, legacy_gates = legacy.preflight()
    independent = check.letters.rebuild_language()
    assert independent['model_sha256'] == language['model_sha256']
    check.letters.audit_gates(legacy_gates, independent)
    output = {'legacy_letters': legacy_gates, 'mechanics': [], 'masked': [], 'unknown': [], 'controls': []}
    for i in range(64):
        raw, H, best, n = mechanics_fixture(i)
        actual = pipeline.view(raw, H, best, n)
        assert actual == check.view(raw, H, best, n)
        output['mechanics'].append(digest(actual))
        v, key, mask = masked_fixture(i)
        expected = check.masked_score(v, key, independent, mask)
        actual_score = pipeline.masked_score(v, key, language, mask)
        check.close(actual_score, expected)
        if i == 0:
            _, suffix = check.letters.parts(v['symbol_rows'])
            plain_score = check.letters.scalar_score(suffix, key, independent)
            for field in ('total', 'markov', 'monogram_prior', 'chars', 'windows', 'per_character'):
                assert math.isclose(actual_score[field], plain_score[field], abs_tol=1e-8)
        output['masked'].append({'view_sha256': digest(v), 'mapping_sha256': digest(key),
                                 'mask_sha256': digest(mask), 'score': actual_score})
    for i in range(16):
        v, key = unknown_fixture(i)
        text = pipeline.render(v, key)
        assert text == check.render(v, key)
        assert all(set(row[2 * len(row) // 3:]) == {'?'} for row in text.values())
        output['unknown'].append(digest(text))
        pool = control_fixture(i)
        assert pool == check.control_fixture(i)
        transformed, metadata = controls.conditional_pool(pool, i)
        expected_pairs = [check.conditional_view(v, i) for v in pool]
        assert transformed == [v for v, _ in expected_pairs]
        assert metadata['candidates'] == [r for _, r in expected_pairs] and metadata['nondegenerate']
        assert pipeline.common_mask(pool) == pipeline.common_mask(transformed)
        for v in pool:
            global_rows = {name: [(c + 1) % 26 if c >= 0 else -1 for c in row] for name, row in v['symbol_rows'].items()}
            assert controls.global_equivalent(v['symbol_rows'], global_rows)
            assert controls.global_equivalent(v['symbol_rows'], v['symbol_rows'])
        output['controls'].append({'pool_sha256': digest(pool), 'transformed_sha256': digest(transformed),
                                   'common_mask_sha256': digest(pipeline.common_mask(pool)), 'metadata': metadata})
        if i == 0:
            budget_pool, budget_control = pool, transformed
    budget = pipeline.fit_pool(budget_pool, language, 100, 3, 37, None)
    control_budget = pipeline.fit_pool(budget_control, language, 101, 3, 37, None)
    deadline = pipeline.fit_pool(budget_pool, language, 102, 3, 37, 0)
    for pool, fit, index, count in ((budget_pool, budget, 100, 333), (budget_control, control_budget, 101, 333), (budget_pool, deadline, 102, 0)):
        assert check.audit_pool(pool, fit, independent, index, 3, 37) == count
    assert deadline['status'] == 'UNKNOWN_INCOMPLETE_CANDIDATES'
    output['budget'] = budget
    output['control_budget'] = control_budget
    output['deadline'] = deadline
    values = source()
    plants = [plant(i, values) for i in range(8)]
    assert plants == [check.plant(i, values) for i in range(8)]
    overlaps = overlap_check(plants)
    assert overlaps == check.overlap_check(plants)
    output['overlap_check'] = overlaps
    output['plants'] = [{'index': p['index'], 'offset': p['offset'], 'status': p['status'],
                         'raw_sha256': digest(p['raw']) if 'raw' in p else None,
                         'full_raw_coverage': len({c for row in p.get('raw', {}).values() for c in row})} for p in plants]
    output['capability_gate_passed'] = all(r['status'] == 'UNEXPOSED_KEY' for r in overlaps)
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    pinned = controls.fixed_mask(corpus)
    assert pinned == check.raw_mask(corpus)
    output['raw_controls'] = []
    for j in range(16):
        raw, permutations = controls.raw_control(corpus, pinned, j)
        assert (raw, permutations) == check.raw_control(corpus, pinned, j)
        info = controls.raw_invariants(corpus, raw, pinned)
        old_info = check.rawcheck.invariants(raw, corpus, pinned)
        assert info['changed_cells'] == old_info['changed_cells']
        assert info['global_renaming_equivalent'] == old_info['global_renaming_equivalent']
        output['raw_controls'].append({'index': j, 'raw_sha256': digest(raw), 'permutations_sha256': digest(permutations), **info})
    output['raw_control_gate_passed'] = all(r['changed_cells'] > 0 and not r['global_renaming_equivalent'] for r in output['raw_controls'])
    return language, output


def main():
    path = ROOT / 'results/joint_reserve_language_preflight.json'
    assert not path.exists(), 'Preserve original N44 preflight'
    language, result = gates()
    report = {'schema': 'eyes-joint-reserve-language-preflight-v1', 'gates': result,
              'model_sha256': language['model_sha256'], 'hashes': check.code_hashes()}
    check.audit_preflight(report)
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('PASS:N44mechanics/maskedscoring/unknownrows/poolcontrols/matchedbudget/source/keyexposure preflight')
    print('Full-calibration admission:', result['capability_gate_passed'], 'raw-control admission:', result['raw_control_gate_passed'])
    print('Preflight SHA256:', sha(path))


if __name__ == '__main__':
    main()
