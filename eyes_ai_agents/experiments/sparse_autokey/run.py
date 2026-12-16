"""N24 Stage1 structural q recovery only; no Noita/translation fitting."""
import itertools
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.language import MODES, normalized, alphabet, digest, file_hash
from experiments.sparse_autokey.model import prefix_edges, solve

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED, OFFSETS = 2026102723, (1500, 7500)


def canonical(q):
    inverse = pow((q[1] - q[0]) % len(q), -1, len(q))
    return [((x - q[0]) * inverse) % len(q) for x in q]


def codes(raw, q):
    output = {}
    for name in NAMES:
        previous, row = 0, []
        for value in raw[name]:
            row.append((q[value] - q[previous]) % 83)
            previous = value
        output[name] = row
    return output


def plant(text, symbols, index, seed):
    band = text[7 * len(text) // 10:8 * len(text) // 10]
    source = band[OFFSETS[index]:OFFSETS[index] + 1036]
    assert len(source) == 1036
    rng = random.Random(seed)
    q = [0] + rng.sample(range(1, 83), 82)
    increments = rng.sample(range(1, 83), len(symbols))
    inverse = [q.index(i) for i in range(83)]
    plain, raw, at = {}, {}, 0
    for name, length in zip(NAMES, LENGTHS):
        targets = [symbols.index(c) for c in source[at:at + length]]
        coordinate, row = 0, []
        for target in targets:
            coordinate = (coordinate + increments[target]) % 83
            row.append(inverse[coordinate])
        raw[name], plain[name] = row, targets
        at += length
    return {'q': q, 'increments': increments, 'raw': raw, 'plain': plain,
            'observed_raw_labels': len(set(sum(raw.values(), [])))}


def oracle(n, edges, cap):
    best = None
    for tail in itertools.permutations(range(1, n)):
        q = [0] + list(tail)
        support = {(q[b] - q[a]) % n for a, b, _ in edges}
        if 0 not in support and len(support) <= cap:
            best = len(support) if best is None else min(best, len(support))
    return best


def tiny_cases():
    rng = random.Random(SEED)
    cases = []
    options = list(itertools.product(range(5), repeat=2))
    for i in range(64):
        cap = i % 4 + 1
        if i < 32:
            edges = [[a, b, 1] for a, b in rng.sample(options, rng.randrange(1, 14))]
        else:
            q = [0] + rng.sample(range(1, 5), 4)
            allowed = rng.sample(range(1, 5), cap)
            inverse = [q.index(k) for k in range(5)]
            edges = [[a, inverse[(q[a] + d) % 5], 1] for a in range(5) for d in allowed]
        edges.sort()
        optimum = oracle(5, edges, cap)
        fitted = solve(5, edges, cap, SEED + 3000 + i)
        if optimum is None:
            assert fitted['status'] == 'INFEASIBLE'
        else:
            assert fitted['status'] == 'OPTIMAL' and fitted['objective'] == optimum
        cases.append({'edges': edges, 'cap': cap, 'oracle_optimum': optimum, 'fit': fitted})
    return cases


def main():
    tiny = tiny_cases()
    corpus_path = ROOT / 'data/corpus.json'
    assert file_hash(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads(corpus_path.read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    assert tuple(len(data['full'][n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    resources = ROOT / 'experiments/homophonic_language/resources'
    receipt = json.loads((resources / 'receipt.json').read_text())
    texts = {mode: normalized(mode)[0] for mode in MODES}
    for mode, text in texts.items():
        assert hashlib.sha256(text.encode()).hexdigest() == receipt['modes'][mode]['normalized_sha256']
        for index in range(2):
            assert len(text[7 * len(text) // 10:8 * len(text) // 10][OFFSETS[index]:OFFSETS[index] + 1036]) == 1036
    for language, info in receipt['resources'].items():
        assert file_hash(resources / (language + '.txt')) == info['sha256']
    pinned = (corpus_path, Path(__file__), HERE / 'model.py', HERE / 'PROTOCOL.md', HERE / 'test_engine.py',
              ROOT / 'experiments/homophonic_language/language.py', resources / 'en.txt', resources / 'fi.txt',
              resources / 'receipt.json', ROOT / 'experiments/conditional_gap/resources/analytical_overview.txt')
    report = {'schema': 'eyes-sparse-autokey-structural-gates-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'stage': 'synthetic q recovery only;translation still uncalibrated', 'target_fits': 0, 'control_fits': 0,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in pinned},
              'tiny_cases': tiny, 'modes': {}, 'run_status': 'running',
              'limitations': ['Narrow deterministic-increment subfamily;N23failure unchanged.',
                              'UNKNOWN/nonrecovered compatible keys are not cipher/language exclusions.',
                              'A sparse embedding or recovered q alone is not plaintext or complete admission.']}
    output = ROOT / 'results/sparse_autokey_gates.json'

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    for mi, mode in enumerate(MODES):
        symbols, seed = alphabet(mode), SEED + 10000 * mi
        info = {'alphabet': symbols, 'band_offsets': list(OFFSETS), 'recovery': [], 'structural_gates_passed': False}
        report['modes'][mode] = info
        save()
        for index in range(2):
            planted = plant(texts[mode], symbols, index, seed + 100 + index)
            raw, true_q = planted['raw'], planted['q']
            entry = {'plant_seed': seed + 100 + index, 'solver_seed': seed + 200 + index,
                     'observed_raw_labels': planted['observed_raw_labels'], 'raw_sha256': digest(raw),
                     'plaintext_sha256': digest(planted['plain']), 'planted_q': true_q,
                     'planted_increments': planted['increments'],
                     'planted_key_sha256': digest({'q': true_q, 'increments': planted['increments']})}
            if planted['observed_raw_labels'] != 83:
                info['recovery'].append(dict(entry, status='UNKNOWN_COVERAGE', passed=False))
                save()
                continue
            edges = prefix_edges(raw, NAMES)
            true_support = sorted({(true_q[b] - true_q[a]) % 83 for a, b, _ in edges})
            assert 0 not in true_support and len(true_support) <= len(symbols)
            fitted = solve(83, edges, len(symbols), seed + 200 + index)
            assert fitted['status'] != 'INFEASIBLE', 'DEFECT:known planted key satisfies exact constraints'
            result = dict(entry, edges_sha256=digest(edges), fit=fitted, true_prefix_support_size=len(true_support),
                          status='STRUCTURAL_FIT', passed=False)
            if 'q' in fitted:
                recovered = canonical(fitted['q'])
                expected = canonical(true_q)
                result['canonical_q_sha256'] = digest(recovered)
                result['q_accuracy'] = sum(a == b for a, b in zip(recovered, expected)) / 83
                result['q_exact'] = recovered == expected
                decoded = codes(raw, fitted['q'])
                support = set(fitted['support'])
                suffix = [x for name in NAMES for x in decoded[name][2 * len(raw[name]) // 3:]]
                result['frozen_suffix_supported'] = sum(x in support for x in suffix)
                result['frozen_suffix_total'] = len(suffix)
                result['passed'] = result['q_exact'] and result['frozen_suffix_supported'] / len(suffix) >= .9
            info['recovery'].append(result)
            save()
            print(mode, 'plant', index, fitted['status'], 'q_accuracy=', result.get('q_accuracy'),
                  'passed=', result['passed'], flush=True)
        info['structural_gates_passed'] = all(x['passed'] for x in info['recovery'])
        save()
    report['run_status'] = 'finished;independent structural audit required;no target admission'
    save()
    print('Report SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
