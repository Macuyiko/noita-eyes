"""Calibration of isolated shuffle merges on the previously exposed Mead crib."""
import hashlib
import itertools
import json
import random
from pathlib import Path

import numpy as np
from allomorph_transcribing import passes

here = Path(__file__).resolve().parent
source = here / "mead_class_screen.md"
text = source.read_text(encoding="utf-8").split("Plaintext candidate: ")[1].splitlines()[0]
alphabet = sorted(set(text))
plaintext = np.array([alphabet.index(c) for c in text])
assert len(text) == 118 and len(alphabet) == 27


def digest(obj):
    return hashlib.sha256(json.dumps(obj).encode()).hexdigest()


def trial(seed, family):
    rng = random.Random(seed)
    classes = [i % 3 for i in range(len(alphabet))]
    rng.shuffle(classes)
    deck = rng.sample(range(83), 83)
    heads = rng.sample(range(83), len(alphabet))
    base = rng.sample(range(83), 83)
    rows = []
    for _ in range(3):
        if family == "independent":
            rows.append(rng.sample(range(83), 83))
        else:
            row = base.copy()
            a, b = rng.sample(range(83), 2)
            row[a], row[b] = row[b], row[a]
            rows.append(row)
    assert len({tuple(row) for row in rows}) == 3
    key_hash = digest([deck, heads, classes, rows])
    ciphertext = []
    for letter in plaintext:
        ciphertext.append(deck[heads[letter]])
        deck = [deck[i] for i in rows[classes[letter]]]
    result = []
    for length in (25, 118):
        pt = plaintext[:length]
        ct = np.array(ciphertext[:length])
        assert passes(pt, ct, np.array(classes)[pt], 83)
        possible = 0
        edges = []
        for a, b in itertools.combinations(sorted(set(pt.tolist())), 2):
            possible += int(classes[a] != classes[b])
            if not passes(pt, ct, np.where(pt == b, a, pt), 83):
                assert classes[a] != classes[b]
                edges.append((a, b))
        edge_set = set(edges)
        triangle = any((a,c) in edge_set and (b,c) in edge_set for a,b in edges for c in range(b+1,len(alphabet)))
        result.append(dict(length=length, different=possible, edges=edges, triangle=triangle))
    return dict(seed=seed, family=family, key_hash=key_hash, results=result)


records = [trial(168500+i, family) for family in ("independent","one_swap") for i in range(12)]
files = [source, Path(__file__), here/"allomorph_transcribing.py"]
Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=records,
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
    scope="Planted only. Zero-based prefixes [0,25), [0,118). Same text and matched heads/classes across families.")))
for family in ("independent","one_swap"):
    for n in (25,118):
        rs=[r for t in records if t["family"]==family for r in t["results"] if r["length"]==n]
        print(family,n,sum(len(r["edges"]) for r in rs),sum(r["different"] for r in rs),
              sum(bool(r["edges"]) for r in rs),sum(r["triangle"] for r in rs))
