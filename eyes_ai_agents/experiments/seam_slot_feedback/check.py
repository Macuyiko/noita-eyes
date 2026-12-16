import hashlib
import json
from pathlib import Path

from run import ROOT, roots_from


def load(p):
    return json.loads((ROOT / p).read_bytes())


report = load("experiments/seam_slot_feedback/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
for name, branches in report["results"].items():
    gap = 67 if name == "P4_data" else 68
    for branch in branches:
        assert branch["status"] == "OPEN"
        root = roots_from(branch["forward"]["trace"] + branch["inverse"]["trace"], 83 * len(states) + 2)
        decks = {cell: [root(83 * i + c) for c in range(83)] for cell, i in states.items()}
        assert all(len(set(d)) == 83 for d in decks.values())
        assert all(root(a) == root(b) for a, b in branch["initial_equal"])
        assert all(root(a) != root(b) for a, b in branch["moved"])
        assert decks["E4", gap][62] == decks["E5", gap + 1][rows["E5"][gap + 1]]
        hidden = {decks["E4", gap][c] for c in (38, rows["E4"][gap - 1])}
        assert hidden == set(map(root, branch["hidden"])) and len(hidden) == 2
        reads = {(n, raw): decks[n, raw][rows[n][raw]]
                 for n, raw in states if raw < len(rows[n])}
        assert not hidden.intersection(reads.values())
        for group in branch["groups"]:
            assert len({reads[n, t + 1] for n, t in group}) == 1
            partial = {}
            for n, t in group:
                for a, b in zip(decks[n, t + 1], decks[n, t + 2], strict=True):
                    assert partial.setdefault(a, b) == b
                    assert partial.setdefault(b, a) == a
        assert branch["history"][-1]["destination_links"] == 0
print("PASS: forced raw slots, moved-card inequalities and all partial involutions")
