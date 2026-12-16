from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
report = json.loads((HERE / 'result.json').read_bytes())
for path, expected in report['hashes'].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected
corpus = json.loads((ROOT / 'data/corpus.json').read_bytes())
prior = json.loads((ROOT / 'experiments/switched_slot_transport/result.json').read_bytes())
policy = json.loads((ROOT / 'experiments/xgak_policy_closure/result.json').read_bytes())
groups = next(p['groups'] for p in policy['policies'] if p['name'] == 'full139')
group_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
states = [(n, t) for n in corpus['names'] for t in range(len(corpus['full'][n]))]
state_index = {state: i for i, state in enumerate(states)}
slots = (83 * len(states), 83 * len(states) + 1)


def emitted(n, t):
    return 83 * state_index[n, t] + corpus['full'][n][t + 1]


def audit_case(case):
    old = prior['cases'][case['prior_index']]
    part = case['partition']
    affected = [group_of['E4', t - 1] for t in old['cover']]
    merged = [group for i, group in enumerate(groups) if i not in affected]
    for bit in sorted(set(part)):
        merged.append([cell for g, label in zip(affected, part) if label == bit for cell in groups[g]])
    edges = [{(state_index[tuple(a)], state_index[tuple(b)])
              for a, b in itertools.combinations(group, 2)} for group in merged]
    watched = {emitted(*cell) for g in affected for cell in groups[g]}
    anchors = []
    for i in range(47):
        left, right = emitted('E4', 50 + i), emitted('E5', 51 + i)
        bit = old['orientations'].get(str(i))
        if bit is None:
            anchors.append((left, right))
        else:
            anchors.extend([(left, slots[bit]), (right, slots[1 - bit])])
    roots = list(range(slots[1] + 1))
    sizes = [1] * len(roots)

    def find(i):
        if roots[i] != i:
            roots[i] = find(roots[i])
        return roots[i]

    result = case['result']
    for x, y, (kind, *reason) in result['trace']:
        if kind == 'anchor':
            assert (x, y) == anchors[reason[0]]
        elif kind == 'domain':
            occupant, = reason
            assert x in watched and occupant != x and occupant // 83 == x // 83
            assert y in slots and find(occupant) == find(slots[1 - slots.index(y)])
        else:
            assert kind == 'transport'
            g, u, v = reason
            assert find(u) == find(v)
            delta = x - u
            assert delta in (-83, 83) and y - v == delta
            assert (min(x, u) // 83, min(y, v) // 83) in edges[g]
        a, b = find(x), find(y)
        assert a != b
        if sizes[a] < sizes[b]:
            a, b = b, a
        roots[b] = a
        sizes[a] += sizes[b]
    assert all(find(a) == find(b) for a, b in anchors)
    status = result['status']
    if status == 'COLLISION':
        a, b = result['collision']
        assert a != b and find(a) == find(b)
        assert {a, b} == set(slots) or (max(a, b) < slots[0] and a // 83 == b // 83)
    elif status == 'EMPTY_DOMAIN':
        node, a, b = result['collision']
        assert node in watched and node not in (a, b) and node // 83 == a // 83 == b // 83
        assert find(a) == find(slots[0]) and find(b) == find(slots[1])
    else:
        assert status == 'NO_COLLISION'
        deck_slots = [[find(83 * s + c) for c in range(83)] for s in range(len(states))]
        assert all(len(set(row)) == 83 for row in deck_slots)
        a_slot, b_slot = map(find, slots)
        assert a_slot != b_slot
        unresolved = {x for x in watched if find(x) not in (a_slot, b_slot)}
        assert unresolved == set(result['unresolved'])
        assert all(a_slot not in deck_slots[x // 83] and b_slot not in deck_slots[x // 83] for x in unresolved)
        for group in edges:
            for a, b in group:
                for old_offset, new_offset in [(0, 1), (1, 0)]:
                    transport = dict(zip(deck_slots[b + old_offset], deck_slots[b + new_offset]))
                    for u, v in zip(deck_slots[a + old_offset], deck_slots[a + new_offset]):
                        if u in transport:
                            assert transport[u] == v
    return status, len(result.get('unresolved', []))


expected = {(i, (0, *bits)) for i in range(32) for bits in itertools.product(range(2), repeat=3)}
counts = Counter()
unresolved = Counter()
for case in report['cases']:
    expected.remove((case['prior_index'], tuple(case['partition'])))
    status, open_domains = audit_case(case)
    counts[status] += 1
    if status == 'NO_COLLISION':
        unresolved[open_domains] += 1
assert not expected
print('PASS', dict(counts), 'surviving cases by open domain count', dict(sorted(unresolved.items())))
