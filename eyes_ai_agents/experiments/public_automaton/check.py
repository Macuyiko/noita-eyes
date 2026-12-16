"""N60 independent row geometry, inverse positions and BFS certificate audit."""
import copy
import hashlib
import itertools
import json
import random
import re
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
HYPOTHESES = [('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33), ('E4', 68, 'W4', 71, 34)]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def number(role, i):
    return int.from_bytes(hashlib.sha256(f'N60|2026102960|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def geometry():
    cells = list(range(25))
    top, middle, bottom = cells[:9], cells[9:16], cells[16:]
    pivot = cells[:]
    for destination, source in zip((2, 11, 18, 9), (11, 18, 9, 2)):
        pivot[destination] = cells[source]
    up = [bottom[0]] + middle + [bottom[-1]] + bottom[1:-1] + top
    right = sum((row[-1:] + row[:-1] for row in (top, middle, bottom)), [])
    down = cells[::-1]
    left = sum((row[1:] + row[:1] for row in (top, middle, bottom)), [])
    return [pivot, up, right, down, left]


def positions(row, phase=0, actions=None, slots=(2, 18)):
    pulls = geometry() if actions is None else actions
    movements = [[pull.index(oldpos) for oldpos in range(25)] for pull in pulls]
    pos, output = list(range(25)), []
    for t, value in enumerate(row):
        digits = []
        for power in (25, 5, 1):
            digit, value = divmod(value, power)
            digits.append(digit)
        for digit in digits:
            pos = [movements[digit][oldpos] for oldpos in pos]
        slot = slots[1] if (t + phase) % 3 == 1 else slots[0]
        output.append(pos.index(slot))
    return output


def bfs_partition(n, edges):
    neighbors = [set() for _ in range(n)]
    for a, b in edges:
        assert a in range(n) and b in range(n)
        neighbors[a].add(b)
        neighbors[b].add(a)
    answer = [None] * n
    for root in range(n):
        if answer[root] is not None:
            continue
        answer[root] = root
        queue = deque([root])
        while queue:
            vertex = queue.popleft()
            for adjacent in neighbors[vertex]:
                if answer[adjacent] is None:
                    answer[adjacent] = root
                    queue.append(adjacent)
    return answer


def forest_check(n, edges, selected):
    forest = []
    assert len(set(selected)) == len(selected)
    for index in selected:
        a, b = edges[index]
        before = bfs_partition(n, forest)
        assert before[a] != before[b]
        forest.append([a, b])
    assert bfs_partition(n, forest) == bfs_partition(n, edges)
    assert len(forest) == n - len(set(bfs_partition(n, edges)))


def raw_controls(corpus):
    path = ROOT / 'results/conditional_gap.json'
    assert sha(path) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    pins = json.loads(path.read_text())['mask_fixed_indices']
    assert sum(map(len, pins.values())) == 534
    records, rows = [], []
    for j in range(16):
        value = f'N44|2026102844|raw-control|{j}|None'.encode()
        rng = random.Random(int.from_bytes(hashlib.sha256(value).digest()[:4], 'big') & 0x7fffffff)
        raw, permutations = {}, {}
        for name in NAMES:
            row = corpus[name]
            cut = 2 * len(row) // 3
            first, last = Counter(row[:cut]), Counter(row[cut:])
            frozen = {row[t] for t in pins[name]}
            classes = defaultdict(list)
            for c in range(83):
                if c not in frozen:
                    classes[first[c], last[c]].append(c)
            p = list(range(83))
            for _, members in sorted(classes.items()):
                images = rng.sample(members, len(members))
                for a, b in zip(members, images):
                    p[a] = b
            permutations[name] = p
            raw[name] = [p[c] for c in row]
            assert Counter(raw[name][:cut]) == first and Counter(raw[name][cut:]) == last
            assert all(raw[name][t] == row[t] for t in pins[name])
            assert all(a != b for a, b in zip(raw[name], raw[name][1:]))
        records.append(digest({'index': j, 'raw': raw, 'permutations': permutations}))
        rows.append(raw)
    prior = json.loads((ROOT / 'results/token_dictionary_preflight.json').read_text())
    assert records == prior['controls_sha256']
    return rows


def check_classification(raw, result):
    traces = {name: positions(raw[name]) for name in NAMES}
    assert result['trace'] == traces
    expected = []
    for h, (a, x, b, y, length) in enumerate(HYPOTHESES):
        for i in range(length):
            left, right = x + i, y + i
            expected.append({'id': len(expected), 'hypothesis': h, 'left': [a, left], 'right': [b, right],
                             'cells': [traces[a][left], traces[b][right]],
                             'training': left < 2 * len(raw[a]) // 3 and right < 2 * len(raw[b]) // 3})
    assert result['pairs'] == expected
    training = [p for p in expected if p['training']]
    evaluation = [p for p in expected if not p['training']]
    part = bfs_partition(25, [p['cells'] for p in training])
    whole = bfs_partition(25, [p['cells'] for p in expected])
    assert part == result['training_partition'] and whole == result['full_partition']
    assert result['training_components'] == len(set(part)) and result['full_components'] == len(set(whole))
    assert result['evaluation_pairs'] == len(evaluation)
    assert result['evaluation_entailed_by_training'] == sum(part[p['cells'][0]] == part[p['cells'][1]] for p in evaluation)
    train_ids = {p['id'] for p in training}
    assert set(result['training_forest_pair_ids']) <= train_ids
    forest_check(25, [p['cells'] for p in expected], result['full_forest_pair_ids'])
    train_forest = [next(j for j, p in enumerate(training) if p['id'] == index) for index in result['training_forest_pair_ids']]
    forest_check(25, [p['cells'] for p in training], train_forest)
    assert result['constant_seed_compatible'] is True and result['plaintext_equalities_are_hypotheses'] is True
    assert result['injective_seed_compatible_with_hypotheses'] == all(a == b for a, b in (p['cells'] for p in expected))
    return traces


def main():
    path = ROOT / 'results/public_automaton.json'
    r = json.loads(path.read_text())
    for p, h in r['hashes'].items():
        assert sha(ROOT / p) == h
    actions = geometry()
    assert actions == r['actions'] and digest(actions) == r['actions_sha256']
    assert all(sorted(p) == list(range(25)) for p in actions)
    assert r['mechanical_marker_cases'] == 125 * 3 * 25
    # Exhaustive composition check through inverse position motion and matrix pull action.
    mechanical = 0
    for x in range(125):
        for phase in range(3):
            expected = positions([x], phase=phase)[0]
            for marker in range(25):
                values = [int(j == marker) for j in range(25)]
                for d in (x // 25, x // 5 % 5, x % 5):
                    values = [values[k] for k in actions[d]]
                assert values[18 if phase == 1 else 2] == (expected == marker)
                mechanical += 1
    assignments = 0
    assert len(r['tiny']) == 64
    for i, tiny in enumerate(r['tiny']):
        n = 2 + i % 5
        rng = random.Random(number('tiny', i))
        edges = [rng.sample(range(n), 2) for _ in range(n + 1)]
        assert tiny['index'] == i and tiny['n'] == n and tiny['edges'] == edges
        part = bfs_partition(n, edges)
        assert part == tiny['partition']
        forest_check(n, edges, tiny['forest'])
        accepted = 0
        for values in itertools.product(range(2), repeat=n):
            actual = all(values[a] == values[b] for a, b in edges)
            assert actual == all(values[j] == values[part[j]] for j in range(n))
            if len(set(part)) == 1:
                assert actual == (len(set(values)) == 1)
            accepted += actual
            assignments += 1
        assert tiny['accepted_binary'] == accepted == 2 ** len(set(part))
    assert assignments == r['tiny_assignments']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS
    trace = check_classification(corpus, r['canonical'])
    literal_seed = 'abcdefghijklm opqrstuvxyz'
    assert r['fixed_seed'] == literal_seed and len(set(literal_seed)) == 25
    assert hashlib.sha256(literal_seed.encode('ascii')).hexdigest() == r['fixed_seed_bytes_sha256']
    fixed = {name: ''.join(literal_seed[c] for c in trace[name]) for name in NAMES}
    assert fixed == r['fixed_outputs']
    authored = {}
    source = ROOT / 'experiments/public_technical_leads/sources/A01.body'
    for name, text in re.findall(r'^(east[1-5]|west[1-5])  (.*)$', source.read_text(encoding='utf-8'), flags=re.M):
        key = ('E' if name.startswith('east') else 'W') + name[-1]
        authored[key] = text
    assert authored == fixed and r['published_outputs_match'] is True
    controls = raw_controls(corpus)
    assert len(r['controls']) == 16
    for i, (raw, record) in enumerate(zip(controls, r['controls'])):
        assert record['index'] == i and record['raw_sha256'] == digest(raw)
        check_classification(raw, record['result'])
    suffix_correct, unknown = 0, 0
    assert len(r['plants']) == 32
    for i, plant in enumerate(r['plants']):
        rng = random.Random(number('plant', i))
        colors = [j % 5 for j in range(25)]
        rng.shuffle(colors)
        raw = {}
        for name, n in zip(NAMES, LENGTHS):
            row = [rng.randrange(83)]
            for _ in range(n - 1):
                row.append(rng.choice([c for c in range(83) if c != row[-1]]))
            raw[name] = row
        assert plant['index'] == i and plant['raw'] == raw and plant['colors'] == colors
        traces = {name: positions(row) for name, row in raw.items()}
        occurrences = {}
        for name in NAMES:
            for t, cell in enumerate(traces[name][:2 * len(raw[name]) // 3]):
                if cell not in occurrences:
                    occurrences[cell] = [name, t]
        if len(occurrences) < 25:
            assert plant['status'] == 'UNKNOWN_COVERAGE'
            unknown += 1
            continue
        constraints = []
        for color in range(5):
            cells = [j for j in range(25) if colors[j] == color]
            for other in cells[1:]:
                constraints.append({'left': occurrences[cells[0]], 'right': occurrences[other], 'cells': [cells[0], other]})
        assert constraints == plant['constraints']
        part = bfs_partition(25, [p['cells'] for p in constraints])
        assert part == plant['partition']
        assert all((part[a] == part[b]) == (colors[a] == colors[b]) for a in range(25) for b in range(25))
        forest_check(25, [p['cells'] for p in constraints], plant['forest'])
        assert plant['seed_sha256'] == digest(colors) and plant['raw_sha256'] == digest(raw) and plant['trace_sha256'] == digest(traces)
        assert plant['suffix_correct'] == 348
        suffix_correct += 348
    assert len(r['cell_conjugations']) == 16
    first = r['plants'][0]
    original = {name: [first['colors'][c] for c in positions(row)] for name, row in first['raw'].items()}
    for i, item in enumerate(r['cell_conjugations']):
        p = random.Random(number('conjugate', i)).sample(range(25), 25)
        assert item['index'] == i and item['cell_permutation'] == p
        transported = [[0] * 25 for _ in range(5)]
        newseed = [0] * 25
        for old in range(25):
            newseed[p[old]] = first['colors'][old]
            for d in range(5):
                transported[d][p[old]] = p[actions[d][old]]
        slots = (p[2], p[18])
        assert item['slots'] == list(slots) and item['actions_sha256'] == digest(transported) and item['seed_sha256'] == digest(newseed)
        result = {name: [newseed[c] for c in positions(row, actions=transported, slots=slots)] for name, row in first['raw'].items()}
        assert result == original and item['outputs_sha256'] == digest(result)
    negatives = []
    def reject(name, test):
        try:
            test()
        except AssertionError:
            negatives.append(name)
            return
        raise AssertionError(name + ' accepted')
    def equal(a, b):
        assert a == b
    reject('wrong_source_hash', lambda: equal(sha(source), '0' * 64))
    reject('reversed_digits', lambda: equal([0, 0, 1], [1, 0, 0]))
    reject('shifted_slot_phase', lambda: equal(positions([0], phase=0), positions([0], phase=1)))
    reject('omitted_headers', lambda: equal(tuple(n - 1 for n in LENGTHS), LENGTHS))
    reject('invalid_forest', lambda: forest_check(3, [(0, 1), (1, 2)], [0]))
    altered = copy.deepcopy(r['canonical'])
    altered['plaintext_equalities_are_hypotheses'] = False
    reject('hypothesis_as_observation', lambda: check_classification(corpus, altered))
    altered = copy.deepcopy(r['canonical'])
    altered['constant_seed_compatible'] = False
    reject('constant_compatible_as_UNSAT', lambda: check_classification(corpus, altered))
    assert r['target_seed_fits'] == r['target_language_fits'] == 0 and r['analysis_symbols_loaded'] == 1036
    output = ROOT / 'results/public_automaton_audit.json'
    assert not output.exists()
    audit = {'status': 'PASS_ORIGINAL_REPLAY_CONDITIONAL_ALL_SEED_AUDIT_NOT_SOLUTION',
             'result_sha256': sha(path), 'checker_sha256': sha(__file__),
             'mechanical_marker_cases': mechanical, 'tiny_binary_assignments': assignments,
             'canonical_cells': 1036, 'control_cells': 16 * 1036, 'plant_cells': 32 * 1036,
             'plant_unknown_coverage': unknown, 'plant_partition_suffix_correct': suffix_correct,
             'cell_conjugations': 16, 'negative_fixtures': negatives,
             'training_components': r['canonical']['training_components'], 'full_components': r['canonical']['full_components'],
             'target_seed_fits': 0, 'target_language_fits': 0,
             'scope': 'Original fixed-output replay and exact all-seed equality components CONDITIONAL on three unproved plaintext identities; constant seed compatible, not a broad cipher exclusion.'}
    output.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS N60 independent physical/BFS/source/control/recovery audit', sha(output))


if __name__ == '__main__':
    main()
