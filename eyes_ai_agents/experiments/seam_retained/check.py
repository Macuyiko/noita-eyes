import hashlib
import json
from pathlib import Path

from run import ROOT, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/seam_retained/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
baseline = {frozenset((n, t + 1) for n, t in g)
            for g in load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]["groups"]}
for name, outcome in report["outcomes"].items():
    groups = [frozenset((n, t + 1) for n, t in g) for g in outcome["groups"]]
    difference = set(groups) - baseline
    assert baseline <= set(groups)
    assert difference == ({frozenset({("E5", 69), ("W4", 71)})} if name == "retained" else set())
    assert outcome["status"] == "OPEN"
    trace = outcome["normal"]["trace"] + outcome["inverse"]["trace"]
    root = roots_from(trace, 83 * len(states) + 2)
    deck = {cell: [root(83 * i + c) for c in range(83)] for cell, i in states.items()}
    assert all(len(set(d)) == 83 for d in deck.values())
    read = {(n, t): deck[n, t][rows[n][t]] for n, t in states if t < len(rows[n])}
    hidden = {deck[n, t + 1][rows[n][t]] for n, t in read}
    assert len(hidden) == 1 and not hidden.intersection(read.values())
    for n, row in rows.items():
        for raw in range(2, len(row) - 1):
            assert (read[n, raw] == read[n, raw + 1]) == (row[raw - 1] == row[raw + 1])
    for group in groups:
        assert len({read[c] for c in group}) == 1
        mapping = {}
        for n, raw in group:
            for a, b in zip(deck[n, raw], deck[n, raw + 1]):
                assert mapping.setdefault(a, b) == b and mapping.setdefault(b, a) == a
print("PASS: sole new raw tie, distinct cards and all final partial involutions")
