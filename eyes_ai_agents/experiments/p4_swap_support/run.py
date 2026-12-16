from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from


def bound(mapping, present):
    def distinct(a, b):
        return a != b and bool(present[a] & present[b])

    edges = sorted((a, b) for a, b in mapping.items() if a < b and distinct(a, b))
    conflicts = [set() for _ in edges]
    for i, j in combinations(range(len(edges)), 2):
        a, b = edges[i]
        c, d = edges[j]
        if (distinct(a, c) or distinct(b, d)) and (distinct(a, d) or distinct(b, c)):
            conflicts[i].add(j)
            conflicts[j].add(i)
    best = []
    for i, neighbors in enumerate(conflicts):
        clique = [i]
        remaining = neighbors.copy()
        while remaining:
            j = max(remaining, key=lambda j: (len(conflicts[j] & remaining), -j))
            clique.append(j)
            remaining &= conflicts[j]
        if len(clique) > len(best):
            best = clique
    return len(edges), [edges[i] for i in best]


def main():
    assert bound({i: i ^ 1 for i in range(6)}, {i: 1 for i in range(6)}) == (
        3, [(0, 1), (2, 3), (4, 5)])
    files = ["data/corpus.json", "experiments/lag_two_heads/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    case = prior["reports"]["P4/0"]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    states = {(n, t): i for i, (n, t) in enumerate(
        (n, t) for n in corpus["names"] for t in range(1, len(rows[n]) + 1))}
    root = roots_from(case["forward"]["trace"] + case["inverse"]["trace"], 83 * len(states) + 2)
    decks = [[root(83 * i + c) for c in range(83)] for i in range(len(states))]
    present = defaultdict(int)
    for i, deck in enumerate(decks):
        for slot in deck:
            present[slot] |= 1 << i
    results = []
    for group in case["groups"]:
        mapping = {}
        for n, t in group:
            i = states[n, t + 1]
            for a, b in zip(decks[i], decks[i + 1], strict=True):
                assert mapping.setdefault(a, b) == b
                assert mapping.setdefault(b, a) == a
        count, clique = bound(mapping, present)
        results.append(dict(edges=count, clique=clique))
    print("largest clique", max(map(lambda r: len(r["clique"]), results)))
    print("counts", {k: sum(len(r["clique"]) == k for r in results) for k in range(5)})
    files += ["experiments/p4_swap_support/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, groups=results)) + "\n")


if __name__ == "__main__":
    main()
