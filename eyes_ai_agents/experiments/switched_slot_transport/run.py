from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(rows, groups, comparisons, orientations, size):
    states = [(name, t) for name, row in rows.items() for t in range(len(row) + 1)]
    offsets = {state: i * size for i, state in enumerate(states)}
    slot_a = len(states) * size
    slot_b = slot_a + 1
    parent = list(range(slot_b + 1))
    trace = []

    def root(node):
        while node != parent[node]:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def join(x, y, reason):
        a, b = root(x), root(y)
        if a != b:
            parent[max(a, b)] = min(a, b)
            trace.append([x, y, reason])

    def observed(cell):
        name, t = cell
        return offsets[cell] + rows[name][t]

    for i, (left, right) in enumerate(comparisons):
        if i in orientations:
            slots = (slot_a, slot_b) if orientations[i] == 0 else (slot_b, slot_a)
            join(observed(left), slots[0], ['anchor', i, 0])
            join(observed(right), slots[1], ['anchor', i, 1])
        else:
            join(observed(left), observed(right), ['anchor', i, 2])

    edges = [(g, offsets[tuple(a)], offsets[tuple(b)])
             for g, group in enumerate(groups) for a, b in itertools.combinations(group, 2)]
    for sweep in range(129):
        if root(slot_a) == root(slot_b):
            return dict(status='COLLISION', collision=[slot_a, slot_b], trace=trace, sweeps=sweep)
        for offset in offsets.values():
            seen = {}
            for card in range(size):
                node = offset + card
                rep = root(node)
                if rep in seen:
                    return dict(status='COLLISION', collision=[seen[rep], node], trace=trace, sweeps=sweep)
                seen[rep] = node
        if sweep == 128:
            return dict(status='UNKNOWN_CAP', trace=trace, sweeps=sweep)
        before = len(trace)
        for group, a, b in edges:
            for change in (size, -size):
                left, right = (a, b) if change > 0 else (a + size, b + size)
                right_by_root = {root(y): y for y in range(right, right + size)}
                for x in range(left, left + size):
                    y = right_by_root.get(root(x))
                    if y is not None:
                        join(x + change, y + change, ['transport', group, x, y])
        if len(trace) == before:
            return dict(status='NO_COLLISION', trace=trace, sweeps=sweep + 1)


def fixture():
    rng = random.Random(386001)
    decks = [[0, 1, 2, 3], [0, 2, 1, 3]]
    updates = [(2, 3, 0, 1), (3, 2, 1, 0)]
    rows = {'A': [], 'B': []}
    groups = defaultdict(list)
    orientations = {}
    comparisons = []
    for t in range(18):
        letter = rng.randrange(2)
        slots = [letter ^ (deck[0] & 1) for deck in decks]
        comparisons.append((('A', t), ('B', t)))
        if slots[0] != slots[1]:
            orientations[t] = slots[0]
        for i, name in enumerate(rows):
            card = decks[i][slots[i] + 2]
            assert ((decks[i].index(card) - 2) ^ (decks[i][0] & 1)) == letter
            rows[name].append(card)
            groups[letter].append((name, t))
            decks[i] = [decks[i][j] for j in updates[letter]]
    assert orientations
    return rows, list(groups.values()), comparisons, orientations


def main():
    rows, groups, comparisons, orientations = fixture()
    planted = close(rows, groups, comparisons, orientations, 4)
    assert planted['status'] == 'NO_COLLISION'
    # Forcing the same two outputs to use both equal and distinct slots
    # supplies a direct negative for the global A/B inequality.
    i = next(iter(orientations))
    negative = close(rows, groups, comparisons + [comparisons[i]], orientations, 4)
    assert negative['status'] == 'COLLISION'
    paths = [ROOT / p for p in ['data/corpus.json',
                                'experiments/xgak_policy_closure/result.json',
                                'experiments/switched_reads/result.json']]
    corpus, prior, bounds = [json.loads(p.read_bytes()) for p in paths]
    rows = {name: corpus['full'][name][1:] for name in corpus['names']}
    assert sum(map(len, rows.values())) == 1027
    groups = next(p['groups'] for p in prior['policies'] if p['name'] == 'full139')
    case, = bounds['policies']['full139']['conflicts']
    assert case['left'] == ['E4', 51, 98] and case['right'] == ['E5', 52, 99]
    comparisons = [(('E4', t - 1), ('E5', t)) for t in range(51, 98)]
    rng = random.Random(386002)
    permutation = rng.sample(range(83), 83)
    renamed = {n: [permutation[v] for v in row] for n, row in rows.items()}
    cases = []
    for cover in case['covers']:
        outcomes = []
        for bits in itertools.product(range(2), repeat=3):
            choices = {t - 51: bit for t, bit in zip(cover, (0, *bits))}
            result = close(rows, groups, comparisons, choices, 83)
            control = close(renamed, groups, comparisons, choices, 83)
            assert result['status'] == control['status']
            outcomes.append(result['status'])
            cases.append(dict(cover=cover, orientations=choices, result=result))
        print(cover, outcomes, flush=True)
    hashes = {str(p.relative_to(ROOT)): sha(p) for p in [*paths, HERE / 'PLAN.md', HERE / 'run.py']}
    (HERE / 'result.json').write_text(json.dumps(dict(hashes=hashes, cases=cases,
                                                    fixture_status=planted['status'],
                                                    negative_status=negative['status']),
                                               separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
