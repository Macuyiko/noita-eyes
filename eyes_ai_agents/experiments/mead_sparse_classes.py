"""Screen every one- and two-character exceptional class at every cyclic offset."""
from pathlib import Path
from itertools import combinations
import hashlib
import json

import numpy as np
from allomorph_transcribing import passes

here = Path(__file__).resolve().parent
source = here / "mead_class_screen.md"
corpus = here.parent / "data/corpus.json"
text = source.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
alphabet = sorted(set(text))
heads = np.array([alphabet.index(c) for c in text])
ct = np.array(json.loads(corpus.read_bytes())["full"]["E4"][1:119])
assert len(heads) == len(ct) == 118

def screen(inputs, outputs):
    survivors = []
    for size in range(3):
        hits = []
        for indices in combinations(range(len(alphabet)), size):
            classes = np.zeros(len(alphabet), dtype=np.int64)
            for index in indices:
                classes[index] = 1
            if passes(inputs, outputs, classes[inputs], 83):
                hits.append("".join(alphabet[index] for index in indices))
        survivors.append(hits)
    return survivors

deck = list(range(83))
plant = []
for char, head in zip(text, heads):
    plant.append(deck[head])
    step = 2 if char == "e" else 5
    deck = deck[step:] + deck[:step]
    if char == "e":
        deck[2], deck[20] = deck[20], deck[2]
positive = screen(heads, np.array(plant))
assert "e" in positive[1]
offsets = [screen(np.roll(heads, -offset), ct) for offset in range(len(text))]
result = dict(offsets=offsets, plant=positive,
              scope="E4 raw [1,119), exposed placement, private deck entry, fixed injective heads and two shuffle rows. No held-out panel or key fit. All circular text shifts preserve cyclic word order; dependent controls.",
              hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                      [Path(__file__), source, corpus, here / "allomorph_transcribing.py"]})
Path(__file__).with_suffix(".json").write_text(json.dumps(result))
print("target", offsets[0], "plant counts", list(map(len, positive)))
print("rotations with passes", [sum(bool(r[i]) for r in offsets[1:]) for i in range(3)])
