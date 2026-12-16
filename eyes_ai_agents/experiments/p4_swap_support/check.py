import hashlib
import json
from pathlib import Path

from run import ROOT, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/p4_swap_support/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
case = load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]
rows = corpus["full"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
root = roots_from(case["forward"]["trace"] + case["inverse"]["trace"], 83 * len(states) + 2)
layouts = [{root(83 * s + c) for c in range(83)} for s in range(len(states))]
for group, outcome in zip(case["groups"], report["groups"], strict=True):
    transitions = set()
    for n, body in group:
        s = states[n, body + 1]
        transitions.update(tuple(sorted((root(83 * s + c), root(83 * (s + 1) + c))))
                           for c in range(83))
    moved = {(a, b) for a, b in transitions if a != b and
             any(a in layout and b in layout for layout in layouts)}
    assert len(moved) == outcome["edges"]
    assert all(tuple(edge) in moved for edge in outcome["clique"])
    assert len(moved) <= 1
print("PASS: independent physical-distinctness witnesses")
