import hashlib
import json
from pathlib import Path

from run import ROOT, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/lag_two_heads/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
policy = load("experiments/xgak_policy_closure/result.json")
p4 = next(p["groups"] for p in policy["policies"] if p["name"] == "P4")
for key, outcome in report["reports"].items():
    mask = int(key.split("/")[1])
    expected = []
    for n in corpus["names"]:
        row = rows[n]
        for raw in range(3, len(row)):
            if row[raw] == row[raw - 2]:
                same = not mask or (row[raw] >= 100) == (row[raw - 1] >= 100)
                if same:
                    expected.append([n, raw - 2, raw - 1])
    assert outcome["links"] == expected
    label = {tuple(cell): i for i, group in enumerate(outcome["groups"]) for cell in group}
    assert all(len({label[tuple(cell)] for cell in group}) == 1 for group in p4)
    assert all(label[n, t] == label[n, u] for n, t, u in expected)
    initial, inverse = outcome["forward"], outcome["inverse"]
    assert initial["status"] == "NO_COLLISION" and inverse["status"] == "OPEN"
    unions = initial["trace"] + inverse["trace"]
    root = roots_from(unions, 83 * len(states) + 2)
    decks = [[root(83 * i + c) for c in range(83)] for i in range(len(states))]
    assert all(len(set(deck)) == 83 for deck in decks)
    for group in outcome["groups"]:
        reads = set()
        mapping = {}
        for n, t in group:
            i = states[n, t + 1]
            reads.add(decks[i][rows[n][t + 1]])
            for a, b in zip(decks[i], decks[i + 1], strict=True):
                assert mapping.setdefault(a, b) == b
                assert mapping.setdefault(b, a) == a
        assert len(reads) == 1
print("PASS: raw lag-two ties and all final partial involution maps")
