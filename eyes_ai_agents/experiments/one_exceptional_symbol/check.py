import hashlib
import json
from pathlib import Path

from run import ROOT, roots_from


def load(p):
    return json.loads((ROOT / p).read_bytes())


report = load("experiments/one_exceptional_symbol/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
prior = load("experiments/seam_slot_feedback/result.json")["results"]
for name, branches in report["results"].items():
    for branch, initial in zip(branches, prior[name], strict=True):
        assert branch["status"] == "OPEN"
        root = roots_from(branch["proof"], 83 * len(states) + 2)
        decks = {s: [root(83 * i + c) for c in range(83)] for s, i in states.items()}
        assert all(len(set(d)) == 83 for d in decks.values())
        h0, h1 = map(root, initial["hidden"])
        rare = decks["E4", 67][rows["E4"][67]]
        different = {slot for deck in decks.values() if rare in deck for slot in deck if slot != rare}
        maps = {}
        for n, raw in states:
            if raw >= len(rows[n]):
                continue
            card = rows[n][raw]
            h = decks[n, raw][card]
            dest = decks[n, raw + 1][card]
            assert h not in {h0, h1}
            assert (h == rare) == (dest == h0)
            assert h not in different or dest == h1
            partial = maps.setdefault(h, {})
            for a, b in zip(decks[n, raw], decks[n, raw + 1], strict=True):
                assert partial.setdefault(a, b) == b and partial.setdefault(b, a) == a
print("PASS: raw exception head, distinctness implications and final partial maps")
