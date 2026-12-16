import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]

def load(path):
    return json.loads((root / path).read_bytes())

report = load("experiments/shared_reset_orbits/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
policies = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
candidates = load("experiments/previous_eye_gate/result.json")["cases"]


def audit(policy, candidate, unite=False):
    groups = [[(n, t + 1) for n, t in group] for group in policies[policy]]
    covered = {}
    if candidate is not None:
        for raw, bit in zip(candidate["cover"], candidate["partition"], strict=True):
            idx = next(i for i, group in enumerate(groups) if ("E4", raw) in group)
            covered[idx] = bit
    labels = {}
    for i, group in enumerate(groups):
        for n, t in group:
            if i not in covered:
                tag = i
            elif unite:
                tag = "joint"
            else:
                d = rows[n][t - 1] // candidate["place"] % 5
                tag = ("switch", covered[i] ^ int(bool(candidate["mask"] & (1 << d))))
            labels.setdefault(tag, set()).add(rows[n][t])
    adjacency = {x: set() for x in range(83)}
    for group in labels.values():
        for a, b in combinations(group, 2):
            adjacency[a].add(b)
            adjacency[b].add(a)
    parts = []
    while adjacency:
        pending = [min(adjacency)]
        reached = set()
        while pending:
            c = pending.pop()
            if c in adjacency:
                reached.add(c)
                pending.extend(adjacency.pop(c))
        parts.append(sorted(reached))
    return sorted(parts, key=lambda g: (-len(g), g))


for n, parts in report["fixed"].items():
    assert audit(n, None) == parts
for candidate, outcome in zip(candidates, report["switched"], strict=True):
    assert audit("full139", candidate) == outcome["separate"]
    assert audit("full139", candidate, unite=True) == outcome["joined"]
print("PASS: independent raw grouping and connected components")
print("Fixed singleton cards", [g[0] for g in report["fixed"]["P4"] if len(g) == 1])
print("Body card coverage", len({c for row in rows.values() for c in row[1:]}))
