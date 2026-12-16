import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(p):
    return json.loads((ROOT / p).read_bytes())


corpus = load("data/corpus.json")
rows = corpus["full"]
states = [(n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1)]
offset = {state: 83 * i for i, state in enumerate(states)}
head = 83 * len(states)
groups = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
report = load("experiments/two_destinations/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest


def audit(policy, trace, outcome, switched):
    neighbors = {}
    for a, b, _ in trace:
        neighbors.setdefault(a, []).append(b)
        neighbors.setdefault(b, []).append(a)
    rep = {}
    for node in neighbors:
        stack = [node]
        while stack:
            v = stack.pop()
            if v not in rep:
                rep[v] = node
                stack.extend(neighbors[v])

    def component(node):
        return rep.get(node, node)

    destinations = {component(offset[n, raw + 1] + rows[n][raw])
                    for n, raw in states if raw < len(rows[n])}
    sources = {component(offset[n, t + 1] + rows[n][t + 1])
               for group in groups[policy] for n, t in group}
    if switched:
        sources.update((component(head), component(head + 1)))
    assert not destinations & sources and outcome["overlap"] == []
    assert len(destinations) == outcome["vertices"]
    states_by_head = {}
    for n, raw in states:
        for c in range(83):
            label = component(offset[n, raw] + c)
            if label in destinations:
                states_by_head.setdefault(label, set()).add((n, raw))
    assert len(states_by_head) == len(destinations)
    edges = [(a, b) for a, b in combinations(states_by_head, 2)
             if states_by_head[a] & states_by_head[b]]
    assert len(edges) == outcome["edges"]
    even = {node: node for node in destinations}
    odd = {}

    def root(node):
        while even[node] != node:
            node = even[node]
        return node

    # Every edge joins opposite sides. Union equalities along length-two paths.
    for a, b in edges:
        for x, y in [(a, b), (b, a)]:
            if x in odd:
                even[root(y)] = root(odd[x])
            else:
                odd[x] = y
    assert (all(root(a) != root(b) for a, b in edges)) == outcome["bipartite"]


frozen = load("experiments/previous_eye_global/result.json")["cases"]
for case, result in zip(frozen, report["cases"], strict=True):
    audit("full139", case["trace"], result, True)
repaired = load("experiments/common_destination/result.json")["policies"]
for name, result in report["repairs"].items():
    audit(name, repaired[name]["control"]["trace"], result, False)
print("PASS: independent destination edges and parity audit")
