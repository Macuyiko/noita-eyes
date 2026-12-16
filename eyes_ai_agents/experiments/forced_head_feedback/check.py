import hashlib
from itertools import combinations
import json
from pathlib import Path

from run import ROOT, roots_from


def load(p):
    return json.loads((ROOT / p).read_bytes())


report = load("experiments/forced_head_feedback/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
prior = load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
root = roots_from(prior["forward"]["trace"] + prior["inverse"]["trace"], 83 * len(states) + 2)
heads = {(n, t): root(83 * i + rows[n][t]) for (n, t), i in states.items() if t < len(rows[n])}
labels = {tuple(cell): i for i, group in enumerate(prior["groups"]) for cell in group}
def raw_label(cell):
    n, t = cell
    return labels.get((n, t - 1), cell)
assert len({raw_label(cell) for cell in heads}) == len(set(heads.values()))
assert all(len({heads[n, t + 1] for n, t in group}) == 1 for group in prior["groups"])
assert report["status"] == "OPEN"
assert len(report["history"]) == 1 and report["history"][0]["new_cells"] == []
assert report["history"][0]["closure"]["trace"] == []
pairs = set()
for n in rows:
    for t in range(2, len(rows[n]) - 1):
        equal = rows[n][t - 1] == rows[n][t + 1]
        assert equal == (heads[n, t] == heads[n, t + 1])
        a, b = raw_label((n, t)), raw_label((n, t + 1))
        if not equal and isinstance(a, int) and isinstance(b, int):
            pairs.add(tuple(sorted((a, b))))
print("PASS: no further forced identities,", len(pairs), "distinct forbidden grouped mergers from adjacent reads")
