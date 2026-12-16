"""Independent witness, tiny exhaustive, wheel, source and frozen-q audit."""
import hashlib
import itertools
import json
import random
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.check import ScalarModel, digest, file_hash, NAMES, LENGTHS, MODES

SEED, OFFSETS = 2026102723, (1500, 7500)


def canonical(q):
    origin = q[0]
    step = (q[1] - origin) % len(q)
    inverse = next(i for i in range(1, len(q)) if step * i % len(q) == 1)
    return [(value - origin) * inverse % len(q) for value in q]


def wheel_codes(raw, q):
    output = {}
    order = sorted(range(len(q)), key=q.__getitem__)
    for name in NAMES:
        wheel, row = deque(order), []
        while wheel[0] != 0:
            wheel.rotate(-1)
        for target in raw[name]:
            distance = 0
            while wheel[0] != target:
                wheel.rotate(-1)
                distance += 1
            row.append(distance)
        output[name] = row
    return output


def regenerate(model, index, seed):
    band = model.text[7 * len(model.text) // 10:8 * len(model.text) // 10]
    passage = band[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(passage) == 1036
    rng = random.Random(seed)
    q = [0] + rng.sample(range(1, 83), 82)
    increments = rng.sample(range(1, 83), len(model.alphabet))
    order = sorted(range(83), key=q.__getitem__)
    plain, raw, at = {}, {}, 0
    for name, length in zip(NAMES, LENGTHS):
        values = [model.alphabet.index(c) for c in passage[at:at + length]]
        wheel, row = deque(order), []
        for value in values:
            wheel.rotate(-increments[value])
            row.append(wheel[0])
        plain[name], raw[name] = values, row
        at += length
    assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
    decoded = wheel_codes(raw, q)
    assert all(decoded[name] == [increments[x] for x in plain[name]] for name in NAMES)
    return {'q': q, 'increments': increments, 'raw': raw, 'plain': plain,
            'observed_raw_labels': len(set(sum(raw.values(), [])))}


def edges_from(raw):
    counter = Counter()
    for name in NAMES:
        prefix = raw[name][:len(raw[name]) * 2 // 3]
        counter.update(zip([0] + prefix[:-1], prefix))
    return [[a, b, count] for (a, b), count in sorted(counter.items())]


def tiny_oracle(edges, cap):
    best = None
    for tail in itertools.permutations(range(1, 5)):
        q = [0] + list(tail)
        values = set()
        for a, b, _ in edges:
            wheel = deque(sorted(range(5), key=q.__getitem__))
            while wheel[0] != a:
                wheel.rotate(-1)
            d = 0
            while wheel[0] != b:
                wheel.rotate(-1)
                d += 1
            values.add(d)
        if 0 not in values and len(values) <= cap:
            best = len(values) if best is None else min(best, len(values))
    return best


def verify_hint(hint, edges, n, seed):
    assert sorted(hint['q']) == list(range(n)) and hint['q'][0] == 0
    matrix = np.full((n, n), .5)
    for a, b, count in edges:
        matrix[a, b] += count
    matrix /= matrix.sum(axis=1)[:, None]
    eigenvalues = np.linalg.eigvals(matrix)
    choices = [value for value in eigenvalues if value.imag > 1.e-8]
    if hint['kind'] == 'complex_eigenvector':
        value = complex(*hint['eigenvalue'])
        vector = np.array([complex(*x) for x in hint['eigenvector']])
        assert value.imag > 1.e-8 and choices
        assert np.max(np.abs(matrix @ vector - value * vector)) < 1.e-7
        assert abs(abs(value) - max(map(abs, choices))) < 1.e-7
        phases = [np.arctan2(x.imag, x.real) for x in vector]
        order = sorted(range(n), key=lambda i: (phases[i], i))
        ranks = {label: i for i, label in enumerate(order)}
        assert hint['q'] == [(ranks[i] - ranks[0]) % n for i in range(n)]
    else:
        assert hint['kind'] == 'seed_random_fallback' and not choices
        assert hint['q'] == [0] + random.Random(seed).sample(range(1, n), n - 1)


def verify_fit(fit, edges, n, cap, seed):
    assert fit['n'] == n and fit['cap'] == cap and fit['seed'] == seed
    assert fit['workers'] == 1 and fit['max_wall_seconds'] == 120 and fit['max_deterministic_seconds'] == 30
    assert fit['solver_version'] == '9.15.6755'
    assert len(fit['model_proto_text_sha256']) == 64
    verify_hint(fit['hint'], edges, n, seed)
    assert fit['wall_seconds'] >= 0 and fit['deterministic_seconds'] >= 0
    assert fit['branches'] >= 0 and fit['conflicts'] >= 0
    if fit['status'] in ('OPTIMAL', 'FEASIBLE'):
        q = fit['q']
        assert sorted(q) == list(range(n)) and q[0] == 0
        support = sorted({(q[b] - q[a]) % n for a, b, _ in edges})
        assert support == fit['support'] and 0 not in support and len(support) <= cap
        declared = fit['declared_support']
        assert declared == sorted(set(declared)) and set(support) <= set(declared) <= set(range(1, n))
        assert len(declared) <= cap and fit['objective'] == len(declared)
        assert fit['best_bound'] <= fit['objective'] + 1.e-7
        if fit['status'] == 'OPTIMAL':
            assert len(support) == len(declared) and abs(fit['best_bound'] - fit['objective']) < 1.e-7
    else:
        assert fit['status'] in ('UNKNOWN', 'INFEASIBLE') and 'q' not in fit


def check_tiny(stored):
    assert len(stored) == 64
    rng = random.Random(SEED)
    options = list(itertools.product(range(5), repeat=2))
    for i, record in enumerate(stored):
        cap = i % 4 + 1
        if i < 32:
            edges = [[a, b, 1] for a, b in rng.sample(options, rng.randrange(1, 14))]
        else:
            q = [0] + rng.sample(range(1, 5), 4)
            allowed = rng.sample(range(1, 5), cap)
            inverse = [q.index(k) for k in range(5)]
            edges = [[a, inverse[(q[a] + d) % 5], 1] for a in range(5) for d in allowed]
        edges.sort()
        assert record['edges'] == edges and record['cap'] == cap
        expected = tiny_oracle(edges, cap)
        assert expected == record['oracle_optimum']
        verify_fit(record['fit'], edges, 5, cap, SEED + 3000 + i)
        if expected is None:
            assert record['fit']['status'] == 'INFEASIBLE'
        else:
            assert record['fit']['status'] == 'OPTIMAL' and record['fit']['objective'] == expected


def main():
    path = ROOT / 'results/sparse_autokey_gates.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-sparse-autokey-structural-gates-v1' and report['seed'] == SEED
    assert report['analysis_symbols_loaded'] == 1036 and report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['stage'] == 'synthetic q recovery only;translation still uncalibrated'
    assert report['run_status'] == 'finished;independent structural audit required;no target admission'
    assert report['target_fits'] == report['control_fits'] == 0
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    check_tiny(report['tiny_cases'])
    audit = {'schema': 'eyes-sparse-autokey-independent-structural-audit-v1',
             'report_sha256': file_hash(path), 'checker_sha256': file_hash(Path(__file__)),
             'tiny_exhaustive_cases': 64, 'target_fits': 0, 'control_fits': 0, 'modes': {},
             'scope': 'Semantic witnesses/tiny optima/structural gates only;no full-size UNSAT proof or plaintext recovery.'}
    for mi, mode in enumerate(MODES):
        model = ScalarModel(mode)
        info = report['modes'][mode]
        assert model.alphabet == info['alphabet'] and info['band_offsets'] == list(OFFSETS)
        assert len(info['recovery']) == 2
        verified = []
        seed = SEED + 10000 * mi
        for index, record in enumerate(info['recovery']):
            planted = regenerate(model, index, seed + 100 + index)
            assert record['plant_seed'] == seed + 100 + index and record['solver_seed'] == seed + 200 + index
            assert record['observed_raw_labels'] == planted['observed_raw_labels']
            assert record['raw_sha256'] == digest(planted['raw']) and record['plaintext_sha256'] == digest(planted['plain'])
            assert record['planted_q'] == planted['q'] and record['planted_increments'] == planted['increments']
            assert record['planted_key_sha256'] == digest({'q': planted['q'], 'increments': planted['increments']})
            if planted['observed_raw_labels'] != 83:
                assert record['status'] == 'UNKNOWN_COVERAGE' and not record['passed'] and 'fit' not in record
                verified.append({'status': 'UNKNOWN_COVERAGE', 'passed': False})
                continue
            edges = edges_from(planted['raw'])
            assert digest(edges) == record['edges_sha256']
            true_support = {(planted['q'][b] - planted['q'][a]) % 83 for a, b, _ in edges}
            assert 0 not in true_support and len(true_support) <= len(model.alphabet)
            assert record['true_prefix_support_size'] == len(true_support)
            fit = record['fit']
            assert fit['status'] != 'INFEASIBLE', 'known full-size witness makes exclusion a defect'
            verify_fit(fit, edges, 83, len(model.alphabet), seed + 200 + index)
            result = {'status': fit['status'], 'passed': False, 'wall_seconds': fit['wall_seconds'],
                      'deterministic_seconds': fit['deterministic_seconds'],
                      'prefix_missing_raw_labels': sorted(set(range(83)) - {x for a, b, _ in edges for x in (a, b)})}
            if 'q' in fit:
                recovered, true = canonical(fit['q']), canonical(planted['q'])
                assert record['canonical_q_sha256'] == digest(recovered)
                accuracy = sum(a == b for a, b in zip(recovered, true)) / 83
                assert record['q_accuracy'] == accuracy and record['q_exact'] == (recovered == true)
                decoded = wheel_codes(planted['raw'], fit['q'])
                suffix = [x for name in NAMES for x in decoded[name][len(planted['raw'][name]) * 2 // 3:]]
                supported = sum(x in fit['support'] for x in suffix)
                assert record['frozen_suffix_supported'] == supported and record['frozen_suffix_total'] == len(suffix) == 348
                result.update(q_accuracy=accuracy, q_exact=recovered == true,
                              frozen_suffix_supported=supported, frozen_suffix_total=len(suffix),
                              selected_prefix_support_size=len(fit['support']), true_prefix_support_size=len(true_support))
                result['passed'] = recovered == true and supported / len(suffix) >= .9
            assert result['passed'] == record['passed']
            verified.append(result)
        passed = all(record['passed'] for record in verified)
        assert passed == info['structural_gates_passed']
        audit['modes'][mode] = {'recovery': verified, 'structural_gates_passed': passed, 'target_admitted': False}
        print(mode, 'independent structural gate audit passes;gates_passed=', passed, flush=True)
    output = ROOT / 'results/sparse_autokey_gates_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('Audit SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
