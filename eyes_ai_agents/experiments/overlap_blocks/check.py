"""N52 independent reachability/literal-overlap audit; imports no producer."""
import copy
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def rng(role, i):
    b = hashlib.sha256(f'N52|2026102952|{role}|{i}'.encode()).digest()
    return random.Random(int.from_bytes(b[:4], 'big') & 0x7fffffff)


def prefixes(raw):
    return {name: row[:len(row) * 2 // 3] for name, row in raw.items()}


def reach(graph, start):
    seen, todo = {start}, [start]
    while todo:
        for neighbor in graph[todo.pop()]:
            if neighbor not in seen:
                seen.add(neighbor)
                todo.append(neighbor)
    return seen


def closure(raw, k):
    labels = sorted(set(itertools.chain.from_iterable(raw.values())))
    nodes = [(label, slot) for label in labels for slot in range(k)]
    forest, graph, edges = [], {v: set() for v in nodes}, 0
    for panel, row in raw.items():
        for t in range(len(row) - 1):
            for slot in range(k - 1):
                edges += 1
                a, b = (row[t], slot + 1), (row[t + 1], slot)
                if b not in reach(graph, a):
                    graph[a].add(b)
                    graph[b].add(a)
                    forest.append({'panel': panel, 'interval': [t, t + 2], 'slot': slot, 'values': [row[t], row[t + 1]]})
    groups, unseen = [], set(nodes)
    for node in nodes:
        if node in unseen:
            group = reach(graph, node)
            groups.append(group)
            unseen.difference_update(group)
    assignment = {node: i for i, group in enumerate(groups) for node in group}
    blocks = {str(c): [assignment[c, j] for j in range(k)] for c in labels}
    # Full-edge closure agrees with the sparse forest, no omitted constraint.
    for row in raw.values():
        for x, y in zip(row, row[1:]):
            for j in range(k - 1):
                assert assignment[x, j + 1] == assignment[y, j]
    assert len(forest) == len(nodes) - len(groups)
    return {'k': k, 'raw_sha256': digest(raw), 'labels': labels, 'nodes': len(nodes),
            'constraints_processed': edges, 'components': len(groups), 'blocks': blocks,
            'injective_possible': len({tuple(v) for v in blocks.values()}) == len(labels),
            'constant_only': len(groups) == 1, 'forest': forest}


def model_check(raw, model):
    assert model == closure(raw, model['k'])


def rejection(call):
    try:
        call()
    except AssertionError:
        return True
    raise AssertionError('Malformed fixture accepted')


def negatives():
    raw = {'A': [0, 0, 1, 0, 1, 1]}
    model = closure(raw, 2)
    assert model['constant_only']
    fixtures = []
    for kind in ('coordinate', 'value', 'missing_edge', 'duplicate_edge', 'partition', 'nonconstant'):
        bad = copy.deepcopy(model)
        if kind == 'coordinate':
            bad['forest'][0]['interval'] = [99, 101]
        elif kind == 'value':
            bad['forest'][0]['values'][0] = 99
        elif kind == 'missing_edge':
            bad['forest'].pop()
        elif kind == 'duplicate_edge':
            bad['forest'].append(copy.deepcopy(bad['forest'][0]))
        elif kind == 'partition':
            bad['blocks']['0'][0] = 99
        else:
            bad['constant_only'] = False
        rejection(lambda: model_check(raw, bad))
        fixtures.append(kind)
    singleton = closure({'A': [0], 'B': [1]}, 2)
    assert singleton['constraints_processed'] == 0 and singleton['components'] == 4 and singleton['forest'] == []
    return {'rejected': fixtures, 'panel_join_guard_passed': True}


def plant_check(p):
    i = p['index']
    k, alphabet = (2, 9) if i < 4 else ((3, 4) if i < 8 else (4, 3))
    assert (p['k'], p['alphabet']) == (k, alphabet)
    generator = rng('plant', i)
    words = list(itertools.product(range(alphabet), repeat=k))
    permutation = generator.sample(range(len(words)), len(words))
    assert permutation == p['permutation']
    table = {str(label): list(word) for word, label in zip(words, permutation)}
    assert p['dictionary'] == table and p['key_sha256'] == digest(permutation)
    for name, n in zip(NAMES, LENGTHS):
        text = [generator.randrange(alphabet) for _ in range(n + k - 1)]
        assert text == p['plain'][name]
        assert len(p['raw'][name]) == n
        for t, code in enumerate(p['raw'][name]):
            assert table[str(code)] == text[t:t + k]
    assert p['raw_sha256'] == digest(p['raw']) and p['plain_sha256'] == digest(p['plain'])


def evaluation_check(p, model, evaluation):
    nodes = [(c, j) for c in model['blocks'] for j in range(p['k'])]
    true = p['dictionary']
    exact = all((model['blocks'][a][j] == model['blocks'][b][l]) == (true[a][j] == true[b][l])
                for a, j in nodes for b, l in nodes)
    names = {model['blocks'][a][j]: true[a][j] for a, j in nodes}
    correct, total, unknown, failures = 0, 0, 0, 0
    for name, row in p['raw'].items():
        for t in range(len(row) - 1):
            a, b = model['blocks'].get(str(row[t])), model['blocks'].get(str(row[t + 1]))
            if a is not None and b is not None:
                failures += sum(a[j + 1] != b[j] for j in range(p['k'] - 1))
        # Last slot of ciphertext position t is latent position t+k-1.
        # Prefix inferred latent text ends at floor(2n/3)+k-1, half-open.
        for t in range(2 * len(row) // 3, len(row)):
            total += 1
            block = model['blocks'].get(str(row[t]))
            unknown += block is None
            correct += block is not None and names[block[-1]] == p['plain'][name][t + p['k'] - 1]
    expected = {'exact_prefix_partition': exact, 'training_nodes': len(nodes),
                'suffix_latent_correct': correct, 'suffix_latent_total': total,
                'unknown_suffix_latent': unknown, 'full_overlap_errors': failures,
                'gate_passed': exact and correct == total and unknown == failures == 0}
    assert evaluation == expected


def verify_preflight(report):
    for path, expected in report['hashes'].items():
        assert sha(ROOT / path) == expected, path
    assert report['schema'] == 'eyes-overlap-blocks-preflight-v1'
    assert len(report['tiny']) == 512
    assignments = 0
    for index, item in enumerate(report['tiny']):
        seq = [(index // 2 >> shift) & 1 for shift in reversed(range(8))]
        raw = {'A': seq[:4], 'B': seq[4:]}
        k = 2 + index % 2
        assert item['raw'] == raw and item['k'] == k
        model_check(raw, item['model'])
        allowed, constants, injections = 0, 0, 0
        observed = sorted({c for row in raw.values() for c in row})
        # Literal slot comparisons, not graph components or union operations.
        for number in range(1 << (2 * k)):
            assignments += 1
            block = {c: [(number >> (c * k + j)) & 1 for j in range(k)] for c in range(2)}
            if all(block[row[t]][j + 1] == block[row[t + 1]][j]
                   for row in raw.values() for t in range(3) for j in range(k - 1)):
                allowed += 1
                constants += len({v for c in observed for v in block[c]}) == 1
                injections += len({tuple(block[c]) for c in observed}) == len(observed)
        assert (allowed, constants, injections) == (item['feasible_assignments'], item['constant_assignments'], item['injective_assignments'])
        assert (constants == allowed) == item['model']['constant_only']
        assert bool(injections) == item['model']['injective_possible']
    assert report['literal_dictionary_assignments'] == assignments == 20480
    assert len(report['plants']) == 12
    keys = set()
    for i, item in enumerate(report['plants']):
        p, model = item['plant'], item['model']
        assert p['index'] == i
        plant_check(p)
        assert p['key_sha256'] not in keys
        keys.add(p['key_sha256'])
        model_check(prefixes(p['raw']), model)
        evaluation_check(p, model, item['evaluation'])
    assert len(report['plant_invariances']) == 16
    first = report['plants'][0]
    original = first['model']['blocks']
    for i, item in enumerate(report['plant_invariances']):
        permutation = rng('plant-rename', i).sample(range(81), 81)
        assert item['index'] == i and item['permutation'] == permutation
        raw = {n: [permutation[c] for c in row] for n, row in first['plant']['raw'].items()}
        model_check(prefixes(raw), item['model'])
        transported = item['model']['blocks']
        correspondence = {(original[c][j], transported[str(permutation[int(c)])][j]) for c in original for j in range(2)}
        assert len(correspondence) == len({a for a, b in correspondence}) == len({b for a, b in correspondence})
    antecedents = 0
    assert len(report['all_k_lifts']) == 64
    for i, item in enumerate(report['all_k_lifts']):
        generator = rng('theorem', i)
        raw = {'A': [generator.randrange(2) for _ in range(8)], 'B': [generator.randrange(2) for _ in range(9)]}
        assert item['index'] == i and item['raw'] == raw and len(item['models']) == 5
        for k, model in enumerate(item['models'], 2):
            assert model['k'] == k
            model_check(raw, model)
        if item['models'][0]['constant_only']:
            antecedents += 1
            assert all(m['constant_only'] for m in item['models'])
    assert report['negative_fixtures'] == negatives()
    gate = all(item['evaluation']['gate_passed'] for item in report['plants'])
    assert report['recovery_gate_passed'] == gate and report['target_inferences'] == 0
    return {'recovery_gate_passed': gate, 'tiny_graph_cases': 512, 'literal_assignments': 20480,
            'plants_verified': 12, 'plant_invariances': 16, 'connected_lift_antecedents': antecedents,
            'lift_models_verified': 320, 'negative_fixtures_rejected': 6, 'panel_join_guard': True}


def check_case(raw, case):
    assert case['raw_sha256'] == digest(raw)
    training = prefixes(raw)
    assert case['training_sha256'] == digest(training)
    model_check(training, case['model'])
    assert case['model']['k'] == 2
    assert case['training_cells'] == sum(map(len, training.values())) == 688
    outside, entailed = 0, 0
    blocks = case['model']['blocks']
    for name, row in raw.items():
        for t in range(len(training[name]) - 1, len(row) - 1):
            outside += 1
            a, b = blocks.get(str(row[t])), blocks.get(str(row[t + 1]))
            entailed += a is not None and b is not None and a[1] == b[0]
    assert case['outside_training_edges'] == outside == 348
    assert case['frozen_partition_entailed_edges'] == entailed
    expected = 'CONSTANT_ONLY_ALL_K_GE_2' if case['model']['constant_only'] else 'UNKNOWN_ALL_K'
    assert case['status'] == expected and case['independent_suffix_predictions'] == 0


def raw_controls(corpus):
    pinned = json.loads((ROOT / 'results/conditional_gap.json').read_text(encoding='utf-8'))['mask_fixed_indices']
    prior = json.loads((ROOT / 'results/joint_reserve_language_preflight.json').read_text(encoding='utf-8'))['gates']['raw_controls']
    output = []
    for i in range(16):
        b = hashlib.sha256(f'N44|2026102844|raw-control|{i}|None'.encode()).digest()
        generator = random.Random(int.from_bytes(b[:4], 'big') & 0x7fffffff)
        raw, permutations = {}, {}
        for name in NAMES:
            row = corpus[name]
            split = 2 * len(row) // 3
            counts = Counter(row[:split]), Counter(row[split:])
            fixed = {row[t] for t in pinned[name]}
            groups = {}
            for c in range(83):
                if c not in fixed:
                    groups.setdefault((counts[0][c], counts[1][c]), []).append(c)
            perm = list(range(83))
            for signature in sorted(groups):
                members = groups[signature]
                images = generator.sample(members, len(members))
                for index in range(len(members)):
                    perm[members[index]] = images[index]
            raw[name] = [perm[c] for c in row]
            permutations[name] = perm
            assert Counter(raw[name][:split]) == counts[0] and Counter(raw[name][split:]) == counts[1]
            assert all(raw[name][t] == row[t] for t in pinned[name])
            assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
            assert len(set(zip(row, raw[name]))) == len(set(row)) == len(set(raw[name]))
        assert digest(raw) == prior[i]['raw_sha256'] and digest(permutations) == prior[i]['permutations_sha256']
        output.append((raw, permutations))
    return output


def main():
    pp = ROOT / 'results/overlap_blocks_preflight.json'
    path = ROOT / 'results/overlap_blocks.json'
    preflight = json.loads(pp.read_text(encoding='utf-8'))
    preaudit = verify_preflight(preflight)
    assert preaudit['recovery_gate_passed']
    report = json.loads(path.read_text(encoding='utf-8'))
    assert report['schema'] == 'eyes-overlap-blocks-v1' and report['pre_target_audit'] == preaudit
    for p, expected in report['hashes'].items():
        assert sha(ROOT / p) == expected
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads((ROOT / 'data/corpus.json').read_text(encoding='utf-8'))
    corpus = {name: data['full'][name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS
    assert report['analysis_symbols_loaded'] == sum(map(len, corpus.values())) == 1036
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    check_case(corpus, report['target'])
    assert len(report['controls']) == 16
    for i, ((raw, permutations), c) in enumerate(zip(raw_controls(corpus), report['controls'])):
        assert c['index'] == i and c['raw_sha256'] == digest(raw) and c['permutations_sha256'] == digest(permutations)
        check_case(raw, c['case'])
    assert len(report['global_invariances']) == 16
    target = report['target']['model']['blocks']
    for i, entry in enumerate(report['global_invariances']):
        permutation = rng('target-rename', i).sample(range(83), 83)
        assert entry['index'] == i and entry['permutation'] == permutation
        raw = {name: [permutation[c] for c in row] for name, row in corpus.items()}
        check_case(raw, entry['case'])
        transported = entry['case']['model']['blocks']
        pairs = {(target[c][j], transported[str(permutation[int(c)])][j]) for c in target for j in range(2)}
        assert len(pairs) == len({a for a, b in pairs}) == len({b for a, b in pairs})
    assert report['target_key'] is None and report['language_fits'] == report['native_search_calls'] == 0
    cases = [report['target']] + [c['case'] for c in report['controls']]
    audit = {'schema': 'eyes-overlap-blocks-audit-v1', 'result_sha256': sha(path),
             'preflight_sha256': sha(pp), 'checker_sha256': sha(Path(__file__)), 'preflight': preaudit,
             'target_components': report['target']['model']['components'],
             'target_forest_edges': len(report['target']['model']['forest']),
             'target_labels': len(report['target']['model']['labels']),
             'target_status': report['target']['status'],
             'control_components': [c['case']['model']['components'] for c in report['controls']],
             'cases_checked': len(cases), 'invariances_checked': 16,
             'constraints_processed': sum(c['model']['constraints_processed'] for c in cases),
             'independent_suffix_predictions': 0, 'target_key': None,
             'scope': 'Exact stationary advance-one overlapping-block implications, not language/plaintext/key recovery, general cipher exclusion or historical intent.'}
    output = ROOT / 'results/overlap_blocks_audit.json'
    serialized = json.dumps(audit, indent=2) + '\n'
    if output.exists():
        assert output.read_text(encoding='utf-8') == serialized
    else:
        output.write_text(serialized, encoding='utf-8')
    print('PASS N52 independent BFS/physical-overlap/source/control/forest/gate audit')
    print('Target', audit['target_status'], 'components', audit['target_components'], 'certificate edges', audit['target_forest_edges'])
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
