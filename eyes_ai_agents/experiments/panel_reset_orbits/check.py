from collections import Counter
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]

def load(path):
    return json.loads((root / path).read_bytes())

result = load("experiments/panel_reset_orbits/result.json")
for file, digest in result["hashes"].items():
    assert hashlib.sha256((root / file).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
policies = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
cases = load("experiments/previous_eye_gate/result.json")["cases"]


def audit(policy, case, outcome):
    groups = [[(n, t + 1) for n, t in group] for group in policies[policy]]
    chosen = {}
    if case:
        for t, bit in zip(case["cover"], case["partition"], strict=True):
            chosen[next(i for i, g in enumerate(groups) if ("E4", t) in g)] = bit
    tags = {}
    for i, group in enumerate(groups):
        for n, t in group:
            tag = i
            if i in chosen:
                digit = rows[n][t - 1] // case["place"] % 5
                tag = ("switch", chosen[i] ^ int(bool(case["mask"] & (1 << digit))))
            tags.setdefault(tag, set()).add((n, rows[n][t]))
    for omit, expected in [(None, outcome["full"]), *outcome["omitted"].items()]:
        edges = {}
        for tag, members in tags.items():
            for card in members:
                if card[0] != omit:
                    edges.setdefault(card, set()).add(tag)
        best = 1
        while edges:
            pending = [next(iter(edges))]
            counts = Counter()
            while pending:
                card = pending.pop()
                if card in edges:
                    counts[card[0]] += 1
                    for tag in edges.pop(card):
                        pending.extend(tags[tag])
            best = max(best, max(counts.values()))
        assert best == expected


for name, outcome in result["fixed"].items():
    audit(name, None, outcome)
for case, outcome in zip(cases, result["switches"], strict=True):
    audit("full139", case, outcome)
print("PASS: independent bipartite graph checks for all panel subsets")
