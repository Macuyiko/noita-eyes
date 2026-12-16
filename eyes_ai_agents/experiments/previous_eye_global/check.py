import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/previous_eye_global/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest

corpus = load("data/corpus.json")
rows = corpus["full"]
policies = load("experiments/xgak_policy_closure/result.json")["policies"]
groups = next(policy["groups"] for policy in policies if policy["name"] == "full139")
frozen = load("experiments/previous_eye_gate/result.json")["cases"]
states = {(name, raw): i for i, (name, raw) in enumerate(
    (name, raw) for name in corpus["names"] for raw in range(1, len(rows[name]) + 1)
)}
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


def inputs(case):
    raw_groups = [[(n, t + 1) for n, t in group] for group in groups]
    by_cell = {cell: i for i, group in enumerate(raw_groups) for cell in group}
    selected = {} if case is None else {
        by_cell["E4", t]: bit for t, bit in zip(case["cover"], case["partition"])
    }

    def node(cell):
        n, t = cell
        return 83 * states[cell] + rows[n][t]

    fixed = [group for i, group in enumerate(raw_groups) if i not in selected]
    anchors = [(node(group[0]), node(cell)) for group in fixed for cell in group[1:]]
    merged = fixed[:]
    if selected:
        def flip(n, t):
            value = rows[n][t - 1]
            digits = (value // 25, value // 5 % 5, value % 5)
            digit = digits[(25, 5, 1).index(case["place"])]
            return int(bool(case["mask"] & (1 << digit)))

        first = flip("E4", case["cover"][0])
        anchors.extend((node(cell), head + (first ^ bit ^ flip(*cell)))
                       for i, bit in selected.items() for cell in raw_groups[i])
        merged.extend([cell for i, label in selected.items() if label == bit
                       for cell in raw_groups[i]] for bit in sorted(set(selected.values())))
    return anchors, [set(combinations(map(states.__getitem__, group), 2)) for group in merged]


replay(report["control"], *inputs(None))
assert [result["index"] for result in report["cases"]] == list(range(32))
for case, result in zip(frozen, report["cases"], strict=True):
    replay(result, *inputs(case))
print("PASS: fixed-head contradiction and all 32 global transport results")
