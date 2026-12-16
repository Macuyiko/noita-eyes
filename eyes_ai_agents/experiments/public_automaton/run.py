"""N60 locally written literal Lua semantics; no imported/executed fetched code."""
import hashlib
import itertools
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.public_automaton import check as oracle

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 'abcdefghijklm opqrstuvxyz'
HYPOTHESES = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33), ('E4', 68, 'W4', 71, 34)]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N60|2026102960|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def action(state, direction):
    # Direct original Lua one-based assignments, local implementation only.
    old = [None] + list(state)
    new = old[:]
    if direction == 0:
        new[10], new[3], new[12], new[19] = old[3], old[12], old[19], old[10]
    elif direction == 1:
        for i in range(1, 10):
            new[16 + i] = old[i]
        for i in range(2, 9):
            new[i], new[8 + i] = old[8 + i], old[16 + i]
        new[1], new[9] = old[17], old[25]
    elif direction == 2:
        new[1] = old[9]
        for i in range(2, 10):
            new[i] = old[i - 1]
        new[10] = old[16]
        for i in range(11, 17):
            new[i] = old[i - 1]
        new[17] = old[25]
        for i in range(18, 26):
            new[i] = old[i - 1]
    elif direction == 3:
        for i in range(1, 10):
            new[i], new[26 - i] = old[26 - i], old[i]
        for i in range(1, 4):
            new[9 + i], new[17 - i] = old[17 - i], old[9 + i]
        new[13] = old[13]
    elif direction == 4:
        for i in range(1, 9):
            new[i] = old[i + 1]
        new[9] = old[1]
        for i in range(10, 16):
            new[i] = old[i + 1]
        new[16] = old[10]
        for i in range(17, 25):
            new[i] = old[i + 1]
        new[25] = old[17]
    else:
        raise ValueError(direction)
    return new[1:]


def trace(row, permutations, slots=(2, 18), phase=0):
    state, output = list(range(25)), []
    for t, x in enumerate(row):
        assert 0 <= x < 125
        for d in (x // 25, x // 5 % 5, x % 5):
            state = [state[k] for k in permutations[d]]
        output.append(state[slots[1] if (t + phase) % 3 == 1 else slots[0]])
    return output


def canonical_partition(n, edges):
    parent = list(range(n))
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    forest = []
    for index, (a, b) in enumerate(edges):
        x, y = root(a), root(b)
        if x != y:
            parent[max(x, y)] = min(x, y)
            forest.append(index)
    return [root(x) for x in range(n)], forest


def classify(raw, permutations):
    traces = {name: trace(raw[name], permutations) for name in NAMES}
    pairs = []
    for h, (left, a, right, b, n) in enumerate(HYPOTHESES):
        for j in range(n):
            p, q = a + j, b + j
            pairs.append({'id': len(pairs), 'hypothesis': h, 'left': [left, p], 'right': [right, q],
                          'cells': [traces[left][p], traces[right][q]],
                          'training': p < 2 * len(raw[left]) // 3 and q < 2 * len(raw[right]) // 3})
    training = [p for p in pairs if p['training']]
    evaluation = [p for p in pairs if not p['training']]
    part, forest = canonical_partition(25, [p['cells'] for p in training])
    ordered = training + evaluation
    full, fullforest = canonical_partition(25, [p['cells'] for p in ordered])
    return {'trace': traces, 'pairs': pairs, 'training_partition': part,
            'training_components': len(set(part)), 'training_forest_pair_ids': [training[i]['id'] for i in forest],
            'evaluation_pairs': len(evaluation),
            'evaluation_entailed_by_training': sum(part[p['cells'][0]] == part[p['cells'][1]] for p in evaluation),
            'full_partition': full, 'full_components': len(set(full)),
            'full_forest_pair_ids': [ordered[i]['id'] for i in fullforest],
            'injective_seed_compatible_with_hypotheses': all(a == b for a, b in (p['cells'] for p in pairs)),
            'constant_seed_compatible': True, 'plaintext_equalities_are_hypotheses': True}


def plant(i, permutations):
    rng = random.Random(seed('plant', i))
    colors = [j % 5 for j in range(25)]
    rng.shuffle(colors)
    raw = {}
    for name, n in zip(NAMES, LENGTHS):
        row = [rng.randrange(83)]
        for _ in range(n - 1):
            row.append(rng.choice([c for c in range(83) if c != row[-1]]))
        raw[name] = row
    traces = {name: trace(row, permutations) for name, row in raw.items()}
    positions = {}
    for name in NAMES:
        for t, c in enumerate(traces[name][:2 * len(raw[name]) // 3]):
            positions.setdefault(c, [name, t])
    if len(positions) < 25:
        return {'index': i, 'status': 'UNKNOWN_COVERAGE', 'colors': colors, 'raw': raw}
    constraints = []
    for color in range(5):
        cells = [c for c in range(25) if colors[c] == color]
        for other in cells[1:]:
            constraints.append({'left': positions[cells[0]], 'right': positions[other], 'cells': [cells[0], other]})
    partition, forest = canonical_partition(25, [p['cells'] for p in constraints])
    truth = [min(c for c in range(25) if colors[c] == colors[x]) for x in range(25)]
    assert partition == truth
    correct = sum(partition[c] == truth[c] for name in NAMES for c in traces[name][2 * len(raw[name]) // 3:])
    return {'index': i, 'status': 'RECOVERED_PARTITION_MOD_RENAMING', 'colors': colors, 'raw': raw,
            'constraints': constraints, 'partition': partition, 'forest': forest, 'suffix_correct': correct,
            'seed_sha256': digest(colors), 'raw_sha256': digest(raw), 'trace_sha256': digest(traces)}


def main():
    output = ROOT / 'results/public_automaton.json'
    assert not output.exists()
    # Verify the acquired source chain without executing external content.
    sources = HERE.parent / 'public_technical_leads/sources'
    audit_path = ROOT / 'results/public_technical_leads_audit.json'
    n59 = json.loads(audit_path.read_text())
    for path, expected in n59['hashes'].items():
        assert sha(ROOT / path) == expected
    for receipt_path in sorted(sources.parent.glob('receipt_*.json')):
        for item in json.loads(receipt_path.read_text())['acquisitions']:
            assert sha(ROOT / item['body']) == item['sha256']
    permutations = [action(range(25), d) for d in range(5)]
    assert permutations == oracle.geometry()
    for d, order in ((0, 4), (1, 6), (3, 2)):
        state = list(range(25))
        for _ in range(order):
            state = action(state, d)
        assert state == list(range(25))
    assert action(action(range(25), 2), 4) == list(range(25))
    mechanical_cases = 0
    for x in range(125):
        for phase in range(3):
            actual = trace([x], permutations, phase=phase)[0]
            expected = oracle.positions([x], phase=phase)[0]
            assert actual == expected
            for marker in range(25):
                state = [int(c == marker) for c in range(25)]
                for d in (x // 25, x // 5 % 5, x % 5):
                    state = action(state, d)
                assert state[18 if phase == 1 else 2] == int(expected == marker)
                mechanical_cases += 1
    tiny, assignments = [], 0
    for i in range(64):
        n = 2 + i % 5
        rng = random.Random(seed('tiny', i))
        edges = [rng.sample(range(n), 2) for _ in range(n + 1)]
        part, forest = canonical_partition(n, edges)
        accepted = 0
        for values in itertools.product(range(2), repeat=n):
            literal = all(values[a] == values[b] for a, b in edges)
            predicted = all(values[c] == values[part[c]] for c in range(n))
            assert literal == predicted
            accepted += literal
            assignments += 1
        tiny.append({'index': i, 'n': n, 'edges': edges, 'partition': part, 'forest': forest, 'accepted_binary': accepted})
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads(corpus_path.read_text())['full']
    corpus = {name: corpus[name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS and len(SEED) == len(set(SEED)) == 25
    actual = classify(corpus, permutations)
    fixed = {name: ''.join(SEED[c] for c in row) for name, row in actual['trace'].items()}
    authored = {}
    for line in (sources / 'A01.body').read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'(east|west)([1-5])  (.*)', line)
        if match:
            authored[('E' if match[1] == 'east' else 'W') + match[2]] = match[3]
    assert authored == fixed, 'Original source/canonical conversion mismatch; do not retune'
    from experiments.public_automaton.check import raw_controls
    controls = raw_controls(corpus)
    control_results = [{'index': i, 'raw_sha256': digest(raw), 'result': classify(raw, permutations)} for i, raw in enumerate(controls)]
    plants = [plant(i, permutations) for i in range(32)]
    conjugations = []
    if plants[0]['status'] == 'RECOVERED_PARTITION_MOD_RENAMING':
        first = plants[0]
        original = {name: [first['colors'][c] for c in trace(row, permutations)] for name, row in first['raw'].items()}
        for i in range(16):
            p = random.Random(seed('conjugate', i)).sample(range(25), 25)
            newperms = [[0] * 25 for _ in range(5)]
            newseed = [0] * 25
            for c in range(25):
                newseed[p[c]] = first['colors'][c]
                for d in range(5):
                    newperms[d][p[c]] = p[permutations[d][c]]
            slots = (p[2], p[18])
            decoded = {name: [newseed[c] for c in trace(row, newperms, slots)] for name, row in first['raw'].items()}
            assert decoded == original
            conjugations.append({'index': i, 'cell_permutation': p, 'actions_sha256': digest(newperms),
                                 'seed_sha256': digest(newseed), 'slots': slots, 'outputs_sha256': digest(decoded)})
    files = [Path(__file__), HERE / 'check.py', HERE / 'PROTOCOL.md', HERE / 'FAILURES.md', corpus_path, audit_path,
             sources / 'A01.body', sources / 'A02.body', sources / 'A05.body', sources / 'A06.body',
             ROOT / 'results/conditional_gap.json']
    report = {'schema': 'eyes-public-automaton-v1', 'coordinates': 'zero-based/header-inclusive/half-open',
              'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in files}, 'actions': permutations,
              'actions_sha256': digest(permutations), 'fixed_seed': SEED,
              'fixed_seed_bytes_sha256': hashlib.sha256(SEED.encode('ascii')).hexdigest(),
              'mechanical_marker_cases': mechanical_cases, 'tiny_assignments': assignments, 'tiny': tiny,
              'canonical': actual, 'fixed_outputs': fixed, 'published_outputs_match': True,
              'controls': control_results, 'plants': plants, 'cell_conjugations': conjugations,
              'target_seed_fits': 0, 'target_language_fits': 0, 'analysis_symbols_loaded': 1036,
              'run_status': 'FINISHED_SOURCE_REPLAY_CONDITIONAL_SEED_TEST_AUDIT_PENDING'}
    output.write_text(json.dumps(report, indent=2) + '\n')
    print('Canonical training/full seed components:', actual['training_components'], actual['full_components'])
    print('Controls training/full:', [(c['result']['training_components'], c['result']['full_components']) for c in control_results])
    print('Plant statuses:', {status: sum(p['status'] == status for p in plants) for status in {p['status'] for p in plants}})
    print('N60 result SHA256', sha(output))


if __name__ == '__main__':
    main()
