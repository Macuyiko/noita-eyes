from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path

from run import merged_groups, observations, roots_from

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def load(path):
    return json.loads((ROOT / path).read_bytes())

report = load("experiments/marker_head_ties/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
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



policy = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
stronger = load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]
policy["P4/0"] = stronger["groups"]
old = [(a, b) for a, b, _ in stronger["forward"]["trace"] + stronger["inverse"]["trace"]]
cells = [(n, t) for n, row in rows.items() for t in range(len(row))]
observed, _ = observations(rows, 83, [], {})
counts = Counter(rows[n][t] for n, t in cells)
for name, cases in report["cases"].items():
    assert set(map(int, cases)) == {c for c in counts if counts[c] in (counts[0], counts[27])}
    for c, result in cases.items():
        marker = [(n, raw - 1) for n, row in corpus["full"].items()
                  for raw in range(1, len(row)) if row[raw] == int(c)]
        assert marker == [tuple(cell) for cell in result["marker"]]
        groups = merged_groups(policy[name], marker, cells)
        joined = next(set(g) for g in groups if set(marker) <= set(g))
        expected = set(marker)
        for g in policy[name]:
            cells_in_group = set(map(tuple, g))
            if expected & cells_in_group:
                expected.update(cells_in_group)
        assert joined == expected
        anchors = (old if name == "P4/0" else []) + [
            (observed(g[0]), observed(cell)) for g in groups for cell in g[1:]]
        transitions = [set(combinations((states[c] for c in group), 2)) for group in groups]
        replay(result["normal"], anchors, transitions)
        if result["inverse"] is not None:
            root = roots_from(result["normal"]["trace"] + result["inverse"]["trace"], head + 2)
            assert result["inverse"]["status"] == "OPEN"
            hidden = root(observed(cells[0]) + 83)
            assert all(root(observed(cell)) != hidden for cell in cells)
    if name != "P4/0":
        assert any(("E1", 31) in set(map(tuple, g)) and ("E2", 36) in set(map(tuple, g))
                   for g in policy[name])
assert rows["E1"][31] == 0 and rows["E2"][36] == 78
print("PASS: raw marker coordinates, group expansion and forward transport replay")
