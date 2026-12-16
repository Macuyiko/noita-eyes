from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_slot_transport.run import fixture


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(rows, groups, size, anchors, watched):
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

    for i, (a, b) in enumerate(anchors):
        join(a, b, ['anchor', i])
    edges = [(g, offsets[tuple(a)], offsets[tuple(b)])
             for g, group in enumerate(groups) for a, b in itertools.combinations(group, 2)]
    for sweep in range(129):
        if root(slot_a) == root(slot_b):
            return dict(status='COLLISION', collision=[slot_a, slot_b], trace=trace, sweeps=sweep)
        state_slots = []
        for offset in offsets.values():
            seen = {}
            for card in range(size):
                node = offset + card
                rep = root(node)
                if rep in seen:
                    return dict(status='COLLISION', collision=[seen[rep], node], trace=trace, sweeps=sweep)
                seen[rep] = node
            state_slots.append(seen)
        before = len(trace)
        for node in watched:
            if root(node) in (root(slot_a), root(slot_b)):
                continue
            # The sweep's slot index is a snapshot. A stale entry can miss
            # propagation until the next sweep, but every used match is valid.
            seen = state_slots[node // size]
            occupant_a = seen.get(root(slot_a))
            occupant_b = seen.get(root(slot_b))
            if occupant_a is not None and occupant_b is not None:
                return dict(status='EMPTY_DOMAIN', collision=[node, occupant_a, occupant_b],
                            trace=trace, sweeps=sweep)
            if occupant_a is not None:
                join(node, slot_b, ['domain', occupant_a])
            elif occupant_b is not None:
                join(node, slot_a, ['domain', occupant_b])
        if sweep == 128:
            return dict(status='UNKNOWN_CAP', trace=trace, sweeps=sweep)
        for group, a, b in edges:
            for change in (size, -size):
                left, right = (a, b) if change > 0 else (a + size, b + size)
                right_by_root = {root(y): y for y in range(right, right + size)}
                for x in range(left, left + size):
                    y = right_by_root.get(root(x))
                    if y is not None:
                        join(x + change, y + change, ['transport', group, x, y])
        if len(trace) == before:
            unresolved = [node for node in watched if root(node) not in (root(slot_a), root(slot_b))]
            return dict(status='NO_COLLISION', trace=trace, sweeps=sweep + 1, unresolved=unresolved)


def observations(rows, size, comparisons, orientations):
    states = [(name, t) for name, row in rows.items() for t in range(len(row) + 1)]
    offsets = {state: i * size for i, state in enumerate(states)}
    slot_a = len(states) * size

    def observed(cell):
        name, t = cell
        return offsets[cell] + rows[name][t]

    anchors = []
    for i, (left, right) in enumerate(comparisons):
        if i in orientations:
            bit = orientations[i]
            anchors.extend([(observed(left), slot_a + bit), (observed(right), slot_a + 1 - bit)])
        else:
            anchors.append((observed(left), observed(right)))
    return observed, anchors


def main():
    rows, groups, comparisons, orientations = fixture()
    observed, anchors = observations(rows, 4, comparisons, orientations)
    watched = [observed(tuple(cell)) for group in groups for cell in group]
    assert close(rows, groups, 4, anchors, watched)['status'] == 'NO_COLLISION'
    assert close({'A': [2]}, [], 4, [(0, 8), (1, 9)], [2])['status'] == 'EMPTY_DOMAIN'

    paths = [ROOT / p for p in ['data/corpus.json', 'experiments/xgak_policy_closure/result.json',
                                'experiments/switched_slot_transport/result.json',
                                'experiments/switched_slot_transport/run.py']]
    corpus, policy, prior = [json.loads(p.read_bytes()) for p in paths[:3]]
    rows = {name: corpus['full'][name][1:] for name in corpus['names']}
    assert sum(map(len, rows.values())) == 1027
    groups = next(p['groups'] for p in policy['policies'] if p['name'] == 'full139')
    class_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    comparisons = [(('E4', t - 1), ('E5', t)) for t in range(51, 98)]
    permutation = random.Random(387001).sample(range(83), 83)
    renamed = {name: [permutation[x] for x in row] for name, row in rows.items()}
    cases = []
    for index, case in enumerate(prior['cases']):
        orientations = {int(k): v for k, v in case['orientations'].items()}
        selected = [class_of['E4', t - 1] for t in case['cover']]
        assert len(set(selected)) == 4
        observed, anchors = observations(rows, 83, comparisons, orientations)
        watched = [observed(tuple(cell)) for g in selected for cell in groups[g]]
        outcomes = Counter()
        for bits in itertools.product(range(2), repeat=3):
            partition = (0, *bits)
            merged = [group for i, group in enumerate(groups) if i not in selected]
            for value in set(partition):
                merged.append([cell for g, bit in zip(selected, partition) if bit == value for cell in groups[g]])
            result = close(rows, merged, 83, anchors, watched)
            outcomes[result['status']] += 1
            cases.append(dict(prior_index=index, partition=partition, result=result))
            if index == 0 and not any(bits):
                observe_renamed, anchors_renamed = observations(renamed, 83, comparisons, orientations)
                watched_renamed = [observe_renamed(tuple(cell)) for g in selected for cell in groups[g]]
                control = close(renamed, merged, 83, anchors_renamed, watched_renamed)
                assert control['status'] == result['status']
        print(index, dict(outcomes), flush=True)
    hashes = {str(p.relative_to(ROOT)): sha(p) for p in [*paths, HERE / 'PLAN.md', HERE / 'run.py']}
    (HERE / 'result.json').write_text(json.dumps(dict(hashes=hashes, cases=cases),
                                               separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
