import hashlib
from itertools import combinations
import json
from pathlib import Path

from run import setup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/double_swap_switch/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
groups = next(p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
states = {(n, t): i for i, (n, t) in enumerate(
    (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
head = 83 * len(states)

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



candidates = load("experiments/previous_eye_gate/result.json")["cases"]
expected = {(i, bit) for i, c in enumerate(candidates)
            for bit in range(1 + max(c["partition"]))}
for case in report["cases"]:
    i, bit = case["index"], case["reverse"]
    expected.remove((i, bit))
    merged, anchors, hidden, reads = setup(rows, groups, candidates[i], bit)
    transitions = [set(combinations((states[tuple(c)] for c in group), 2))
                   for group in merged]
    result = case["closure"]
    replay(result, anchors, transitions)
    if result["status"] == "NO_COLLISION":
        roots = list(range(head + 2))

        def root(node):
            while roots[node] != node:
                node = roots[node]
            return node

        for a, b, _ in result["trace"]:
            roots[root(a)] = root(b)
        destinations = set(map(root, hidden))
        status = "HIDDEN_COLLISION" if len(destinations) < 2 or destinations.intersection(map(root, reads)) else "OPEN"
        assert status == case["status"]
    else:
        assert result["status"] == case["status"]
assert not expected
print("PASS: pairing coverage, transport reasons and final closures")
