from collections import defaultdict
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from


def conflict(left, right, coexist):
    for (a, b), (c, d) in product(left, right):
        for slot in a.keys() & c.keys():
            x, y = b[a[slot]], d[c[slot]]
            if x != y and coexist[x] & coexist[y]:
                return [slot, x, y]
    return None


def analyze(decks, groups):
    coexist = defaultdict(int)
    indices = []
    for i, deck in enumerate(decks):
        indices.append({slot: c for c, slot in enumerate(deck)})
        for slot in deck:
            coexist[slot] |= 1 << i
    steps = [[(indices[a], decks[b]) for t in group
              for a, b in ((t, t + 1), (t + 1, t))] for group in groups]
    graph = [set() for _ in groups]
    certificates = []
    for i, j in combinations(range(len(groups)), 2):
        witness = conflict(steps[i], steps[j], coexist)
        if witness is not None:
            graph[i].add(j)
            graph[j].add(i)
            certificates.append([i, j, *witness])
    best = []
    for start in range(len(graph)):
        clique = [start]
        remaining = graph[start].copy()
        while remaining:
            nxt = max(remaining, key=lambda x: (len(graph[x] & remaining), -x))
            clique.append(nxt)
            remaining &= graph[nxt]
        if len(clique) > len(best):
            best = clique
    assert all(b in graph[a] for a, b in combinations(best, 2))
    return dict(edges=certificates, clique=best, groups=len(groups))


def main():
    compatible = [({0: 0}, [1])]
    assert conflict(compatible, compatible, {1: 1}) is None
    assert conflict(compatible, [({0: 0}, [2])], {1: 1, 2: 1}) == [0, 1, 2]
    assert conflict(compatible, [({0: 0}, [2])], {1: 1, 2: 2}) is None
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/common_deck_reset/prefix_result.json", "experiments/involution_shuffle/result.json"]
    corpus, policy, prefix, inverse = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    state = {(n, raw): i for i, (n, raw) in enumerate(
        (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
    p4 = next(p["groups"] for p in policy["policies"] if p["name"] == "P4")
    groups = [[state[n, t + 1] for n, t in group] for group in p4]
    outputs = {}
    for key in ("P4/0", "P4/16"):
        proof = prefix["outcomes"][key]["trace"] + inverse["fixed"][key]["trace"]
        root = roots_from(proof, 83 * len(state) + 2)
        decks = [[root(83 * i + c) for c in range(83)] for i in range(len(state))]
        outcome = analyze(decks, groups)
        outputs[key] = outcome
        print(key, outcome["groups"], len(outcome["edges"]), outcome["clique"], flush=True)
    files += ["experiments/head_merge_screen/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, outcomes=outputs)) + "\n")


if __name__ == "__main__":
    main()
