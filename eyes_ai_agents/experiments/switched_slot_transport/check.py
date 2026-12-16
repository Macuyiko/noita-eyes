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
prior = json.loads((ROOT / 'experiments/xgak_policy_closure/result.json').read_bytes())
bounds = json.loads((ROOT / 'experiments/switched_reads/result.json').read_bytes())
groups = next(p['groups'] for p in prior['policies'] if p['name'] == 'full139')
states = [(n, t) for n in corpus['names'] for t in range(len(corpus['full'][n]))]
state_index = {state: i for i, state in enumerate(states)}
slot_a = 83 * len(states)
slot_b = slot_a + 1
edges = [{(state_index[tuple(a)], state_index[tuple(b)])
          for a, b in itertools.combinations(group, 2)} for group in groups]
cover_options = bounds['policies']['full139']['conflicts'][0]['covers']
expected_cases = {(tuple(cover), (0, *bits)) for cover in cover_options
                  for bits in itertools.product(range(2), repeat=3)}
outcomes = {}
for case in report['cases']:
    switches = {int(k): v for k, v in case['orientations'].items()}
    assert set(switches) == {t - 51 for t in case['cover']}
    expected_cases.remove((tuple(case['cover']), tuple(switches[i] for i in sorted(switches))))
    anchors = {}
    for i in range(47):
        t = i + 51
        left = 83 * state_index['E4', t - 1] + corpus['full']['E4'][t]
        right = 83 * state_index['E5', t] + corpus['full']['E5'][t + 1]
        if i in switches:
            a, b = (slot_a, slot_b) if switches[i] == 0 else (slot_b, slot_a)
            anchors[i, 0] = left, a
            anchors[i, 1] = right, b
        else:
            anchors[i, 2] = left, right
    roots = list(range(slot_b + 1))
    sizes = [1] * len(roots)

    def find(i):
        if roots[i] != i:
            roots[i] = find(roots[i])
        return roots[i]

    result = case['result']
    for x, y, (kind, *details) in result['trace']:
        if kind == 'anchor':
            assert (x, y) == anchors[tuple(details)]
        else:
            assert kind == 'transport'
            group, u, v = details
            assert find(u) == find(v)
            change = x - u
            assert change in (-83, 83) and y - v == change
            original = (min(x, u) // 83, min(y, v) // 83)
            assert original in edges[group]
        a, b = find(x), find(y)
        assert a != b
        if sizes[a] < sizes[b]:
            a, b = b, a
        roots[b] = a
        sizes[a] += sizes[b]
    assert all(find(a) == find(b) for a, b in anchors.values())
    if result['status'] == 'COLLISION':
        a, b = result['collision']
        assert a != b and find(a) == find(b)
        assert {a, b} == {slot_a, slot_b} or (a < slot_a and b < slot_a and a // 83 == b // 83)
    else:
        assert result['status'] == 'NO_COLLISION'
        assert find(slot_a) != find(slot_b)
        slots = [[find(83 * s + c) for c in range(83)] for s in range(len(states))]
        assert all(len(set(row)) == 83 for row in slots)
        for group in edges:
            for a, b in group:
                for origin, dest in ((0, 1), (1, 0)):
                    lookup = dict(zip(slots[b + origin], slots[b + dest]))
                    for u, v in zip(slots[a + origin], slots[a + dest]):
                        if u in lookup:
                            assert lookup[u] == v
    outcomes[result['status']] = outcomes.get(result['status'], 0) + 1
assert not expected_cases
print('PASS: all 32 orientations and all slot-transport certificates', outcomes)
