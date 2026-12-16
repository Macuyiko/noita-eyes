import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/switch_decoder/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
policy = load("experiments/xgak_policy_closure/result.json")
groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
cells_by_group = [[(n, t + 1) for n, t in group] for group in groups]
group_of = {cell: i for i, group in enumerate(cells_by_group) for cell in group}
states = [(n, t) for n in corpus["names"] for t in range(1, len(rows[n]) + 1)]
offsets = {state: 83 * i for i, state in enumerate(states)}
slot_a = 83 * len(states)
prior = load("experiments/previous_eye_global/result.json")["cases"]
candidates = load("experiments/previous_eye_gate/result.json")["cases"]

for case, closure, outcome in zip(candidates, prior, report["cases"], strict=True):
    # Independently label components of the replayed undirected proof graph.
    edges = {}
    for a, b, _ in closure["trace"]:
        edges.setdefault(a, []).append(b)
        edges.setdefault(b, []).append(a)
    component = {}
    for start in edges:
        pending = [start]
        while pending:
            node = pending.pop()
            if node not in component:
                component[node] = start
                pending.extend(edges[node])

    def part(node):
        return component.get(node, node)

    def observed(cell):
        n, t = cell
        return part(offsets[cell] + rows[n][t])

    def gate(n, t):
        digit = rows[n][t - 1] // case["place"] % 5
        return int(bool(case["mask"] & (1 << digit)))

    selected = {group_of["E4", raw] for raw in case["cover"]}
    fixed = {observed(group[0]) for i, group in enumerate(cells_by_group) if i not in selected}
    assert not fixed.intersection((part(slot_a), part(slot_a + 1)))
    assert len(fixed) == len(groups) - len(selected)
    for (n, t), offset in offsets.items():
        if t == len(rows[n]):
            continue
        setting = gate(n, t) ^ gate("E4", case["cover"][0])
        switched = {part(slot_a + (bit ^ setting)) for bit in case["partition"]}
        active = fixed | switched
        if t >= 2:
            assert part(offset + rows[n][t - 1]) not in active
        if (n, t) not in group_of:
            assert observed((n, t)) not in active
    assert outcome == {"status": "OPEN", "history": [
        {"assigned": len(group_of), "fixed_heads": len(fixed), "added": [], "merged": False}
    ]}
print("PASS: independent component replay on all 32 cases")
