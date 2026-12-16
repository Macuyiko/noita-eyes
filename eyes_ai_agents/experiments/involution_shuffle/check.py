import hashlib
from itertools import combinations
import json
from pathlib import Path

from run import HERE, ROOT, build


def load(path):
    return json.loads((ROOT / path).read_bytes())


result = load("experiments/involution_shuffle/result.json")
for name, expected in result["hashes"].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
corpus = load("data/corpus.json")
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
policy = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
states = {(n, t): i for i, (n, t) in enumerate(
    (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
size = 83
heads = size * len(states)


def check(initial, output, name, case=None):
    groups, _ = build(rows, policy[name], case)
    pairs = set()
    for group in groups:
        steps = [states[tuple(cell)] for cell in group]
        oriented = [(s, s + 1) for s in steps] + [(s + 1, s) for s in steps]
        pairs.update(combinations(oriented, 2))
    reps = list(range(heads + 2))

    def rep(x):
        while x != reps[x]:
            x = reps[x]
        return x

    for x, y, _ in initial["trace"]:
        reps[rep(x)] = rep(y)
    for x, y, (a, b, c, d, i, j) in output["trace"]:
        assert ((a, b), (c, d)) in pairs
        assert rep(a * size + i) == rep(c * size + j)
        assert (x, y) == (b * size + i, d * size + j)
        assert rep(x) != rep(y)
        reps[rep(x)] = rep(y)
    assert output["status"] == "OPEN"
    assert rep(heads) != rep(heads + 1)
    deck = [[rep(s * size + c) for c in range(size)] for s in range(len(states))]
    assert all(len(set(row)) == size for row in deck)
    for (a, b), (c, d) in pairs:
        mapping = dict(zip(deck[a], deck[b]))
        assert all(mapping.get(x, y) == y for x, y in zip(deck[c], deck[d]))


candidates = load("experiments/previous_eye_gate/result.json")["cases"]
reset = load("experiments/common_deck_reset/result.json")["switched"]
for case, initial, output in zip(candidates, reset, result["switched"], strict=True):
    check(initial, output, "full139", case)
prefix = load("experiments/common_deck_reset/prefix_result.json")["outcomes"]
for key, output in result["fixed"].items():
    check(prefix[key], output, key.split("/")[0])
print("PASS: all new union reasons and final involution closures")
