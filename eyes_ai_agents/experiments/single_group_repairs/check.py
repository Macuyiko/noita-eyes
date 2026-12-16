import hashlib
import itertools
import json
from pathlib import Path

from run import observations

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def load(p):
    return json.loads((ROOT / p).read_bytes())

result = load("experiments/single_group_repairs/result.json")
for path, digest in result["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
groups = next(p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
states = {(n, t): i for i, (n, t) in enumerate(
    (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
head = 83 * len(states)
observed, _ = observations(rows, 83, [], {})
post = [observed((n, t)) + 83 for n, row in rows.items() for t in range(len(row))]

def replay(result, anchors, transitions):
    roots = list(range(head + 2))

    def find(node):
        while roots[node] != node:
            roots[node] = roots[roots[node]]
            node = roots[node]
        return node

    for x, y, (kind, *reason) in result["trace"]:
        if kind == "anchor":
            assert (x, y) == anchors[reason[0]]
        else:
            assert kind == "transport"
            group, u, v = reason
            assert find(u) == find(v) and x - u == y - v and abs(x - u) == 83
            assert (min(x, u) // 83, min(y, v) // 83) in transitions[group]
        a, b = find(x), find(y)
        assert a != b
        roots[a] = b
    assert all(find(a) == find(b) for a, b in anchors)
    if result["status"] == "COLLISION":
        a, b = result["collision"]
        assert a != b and find(a) == find(b)
        assert {a, b} == {head, head + 1} or (max(a, b) < head and a // 83 == b // 83)
        return
    assert result["status"] == "NO_COLLISION" and find(head) != find(head + 1)
    decks = [[find(83 * i + c) for c in range(83)] for i in range(len(states))]
    assert all(len(set(deck)) == 83 for deck in decks)
    for group in transitions:
        for a, b in group:
            for source, destination in [(0, 1), (1, 0)]:
                lookup = dict(zip(decks[b + source], decks[b + destination]))
                assert all(lookup.get(u, v) == v
                           for u, v in zip(decks[a + source], decks[a + destination]))



def signature(parts):
    return frozenset(frozenset(map(tuple, side)) for side in parts)


def local_pass(partition):
    label = {tuple(cell): i for i, group in enumerate(partition) for cell in group}
    forward, backward = {}, {}
    for raw in range(51, 98):
        a, b = ("E4", raw - 1), ("E5", raw)
        if label[a] != label[b]:
            forward.clear()
            backward.clear()
            continue
        x, y = rows["E4"][raw - 1], rows["E5"][raw]
        if forward.setdefault(x, y) != y or backward.setdefault(y, x) != x:
            return False
    return True


expected = set()
for i, group in enumerate(groups):
    for k in range(1, len(group)):
        for rest in itertools.combinations(group[1:], k - 1):
            first = [group[0], *rest]
            second = [cell for cell in group if cell not in first]
            parts = [first, second]
            changed = [g for j, g in enumerate(groups) if j != i] + parts
            if local_pass(changed):
                expected.add((i, signature(parts)))
actual = {(a["group"], signature(a["parts"])) for a in result["answers"]}
assert actual == expected
for item in result["answers"]:
    changed = [g for j, g in enumerate(groups) if j != item["group"]] + item["parts"]
    anchors = [(observed(tuple(g[0])), observed(tuple(c))) for g in changed for c in g[1:]]
    transitions = [set(itertools.combinations((states[tuple(c)] for c in g), 2)) for g in changed]
    replay(item["generic"], anchors, transitions)
    replay(item["common"], anchors + [(post[0], p) for p in post[1:]], transitions)
print("PASS: all full139 single-group splits and transport proofs")
