import hashlib
from itertools import combinations
import json
from pathlib import Path

from run import ROOT, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/seam_destination_propagation/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
for name, branch in report["results"].items():
    assert branch["status"] == "OPEN"
    root = roots_from(branch["closure"]["trace"] + branch["inverse"]["trace"], 83 * len(states) + 2)

    def slot(n, raw, card):
        return root(83 * states[n, raw] + card)

    reads = {slot(n, raw, rows[n][raw]) for n, raw in states if raw < len(rows[n])}
    dest = {slot(n, raw + 1, rows[n][raw]) for n, raw in states if raw < len(rows[n])}
    assert not reads & dest
    gap = 67 if name == "P4_data" else 68
    previous = slot("E4", gap, rows["E4"][gap - 1])
    a = slot("E4", gap + 1, rows["E4"][gap])
    b = slot("E5", gap + 2, rows["E5"][gap + 1])
    assert previous != b
    assert a == (previous if name == "P4_data" else b)
    edges = {tuple(sorted((previous, b)))}
    for n, raw in states:
        deck = {slot(n, raw, card) for card in range(83)}
        assert len(deck) == 83
        edges.update(combinations(sorted(deck & dest), 2))
    last = branch["history"][-1]
    assert (len(dest), len(edges), last["forced"]) == (last["vertices"], last["edges"], [])
    assert edges == {tuple(sorted((previous, b)))}
print("PASS: raw seam destinations and all final two-slot inequalities")
