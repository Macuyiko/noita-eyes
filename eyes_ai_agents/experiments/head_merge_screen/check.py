import hashlib
from itertools import combinations
import json
from pathlib import Path

from run import ROOT, HERE, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/head_merge_screen/result.json")
for path, expected in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected
corpus = load("data/corpus.json")
rows = corpus["full"]
states = {(n, raw): i for i, (n, raw) in enumerate(
    (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
policy = load("experiments/xgak_policy_closure/result.json")
p4 = next(p["groups"] for p in policy["policies"] if p["name"] == "P4")
prefix = load("experiments/common_deck_reset/prefix_result.json")["outcomes"]
inverse = load("experiments/involution_shuffle/result.json")["fixed"]
for key, outcome in report["outcomes"].items():
    trace = prefix[key]["trace"] + inverse[key]["trace"]
    root = roots_from(trace, 83 * len(states) + 2)
    mappings = []
    layouts = [tuple(root(83 * i + card) for card in range(83)) for i in range(len(states))]
    for group in p4:
        pairs = {}
        for n, t in group:
            start = states[n, t + 1]
            for a, b in zip(layouts[start], layouts[start + 1], strict=True):
                assert pairs.setdefault(a, b) == b
                assert pairs.setdefault(b, a) == a
        mappings.append(pairs)
    neighbors = {tuple(sorted(pair)) for layout in layouts for pair in combinations(layout, 2)}
    witnessed = {(i, j) for i, j, src, dst_a, dst_b in outcome["edges"]
                 if mappings[i][src] == dst_a and mappings[j][src] == dst_b
                 and tuple(sorted((dst_a, dst_b))) in neighbors}
    expected = {(i, j) for i, j in combinations(range(len(p4)), 2)
                if any(tuple(sorted((mappings[i][src], mappings[j][src]))) in neighbors
                       for src in mappings[i].keys() & mappings[j].keys())}
    assert len(witnessed) == len(outcome["edges"])
    assert witnessed == expected
    assert all(tuple(sorted(pair)) in witnessed for pair in combinations(outcome["clique"], 2))
print("PASS: independent symbol maps, all merger edges and clique certificates")
