import hashlib
import json
import math
import random
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "experiments/adaptive_wheel_windows/run.py"
BASELINE = runpy.run_path(str(BASE))
Q = 83


def chart_candidates(framing, root_labels, rng):
    if framing == "ordinary":
        blocks = [list(root_labels)]
        rng.shuffle(blocks[0])
    else:
        # The two overlapping triples and the nearby pair fit in this
        # order. The two other forks use disjoint clusters.
        blocks = [[80, 29, 69, 23, 2, 78], [48, 49], [77, 60, 33]]
        for labels in blocks:
            if rng.randrange(2):
                labels.reverse()
        rng.shuffle(blocks[-1])
    held = set().union(*(set(block) for block in blocks))
    shuffled = [*blocks, *([label] for label in range(Q) if label not in held)]
    rng.shuffle(shuffled)
    order = [label for block in shuffled for label in block]
    chart = [0] * Q
    for rank, label in enumerate(order):
        chart[label] = rank
    return chart


def score(trie, width):
    masks = BASELINE["support"](trie, 1, width)
    _, children, _ = trie
    fails = [i for i, mask in enumerate(masks)
             if not mask and all(masks[j] for j in children[i].values())]
    return len(fails), fails, masks


def evaluate(chart, labels, children, routes, width):
    relabeled = [-1, *(chart[c] for c in labels[1:])]
    return score((relabeled, children, routes), width)


def capture(chart, trie, width, masks):
    labels, children, routes = trie
    relabeled = [-1, *(chart[c] for c in labels[1:])]
    replay = BASELINE["replay"]((relabeled, children, routes), 1, width, masks, width, Q - width)
    return {"chart": chart, "replay": replay}


def graph_search(framing, trie, width, seed):
    rng = random.Random(seed)
    labels, children, routes = trie
    attempts = []
    starts = []
    for i in range(128):
        chart = chart_candidates(framing, children[0], rng)
        cost, fails, masks = evaluate(chart, labels, children, routes, width)
        attempts.append(cost)
        starts.append((cost, chart, fails))
        if not cost:
            return {"stage": "cluster randomization", "attempts": attempts,
                    "refinement": [], "witness": capture(chart, trie, width, masks)}
    if framing != "ordinary":
        return {"stage": "cluster randomization", "attempts": attempts, "refinement": [], "witness": None}

    roots = set(children[0])
    batches = [sorted(roots), sorted(set(range(Q)) - roots)]
    near = []
    for i in range(len(labels)):
        frontier = [i]
        visited = []
        for _ in range(8):
            visited += frontier
            frontier = [j for k in frontier for j in children[k].values()]
        near.append(sorted(set(labels[j] for j in visited if j != 0)))
    refinements = []
    for cost, chart, fails in sorted(starts)[:8]:
        record = [cost]
        for turn in range(1200):
            if rng.randrange(5):
                a = rng.choice(near[rng.choice(fails)])
            else:
                a = rng.randrange(Q)
            b = rng.choice(batches[0 if a in roots else 1])
            if a == b:
                continue
            chart[a], chart[b] = chart[b], chart[a]
            new, new_fails, masks = evaluate(chart, labels, children, routes, width)
            temperature = 1 - 0.9 * turn / 1199
            if new <= cost or rng.random() < math.exp((cost - new) / temperature):
                cost, fails = new, new_fails
                if cost < record[-1]:
                    record.append(cost)
                if not cost:
                    refinements.append(record)
                    return {"stage": "within-block swaps", "attempts": attempts,
                            "refinement": refinements, "witness": capture(chart, trie, width, masks)}
            else:
                chart[a], chart[b] = chart[b], chart[a]
        refinements.append(record)
    return {"stage": "within-block swaps", "attempts": attempts, "refinement": refinements, "witness": None}


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(data)
    full = [corpus["full"][name] for name in corpus["names"]]
    assert sum(map(len, full)) == 1036
    cases = {}
    for framing, offset in (("ordinary", 0), ("external", 1)):
        rows = [row[offset:] for row in full]
        trie = BASELINE["build_trie"](rows)
        lower = max(map(len, trie[1]))
        result = graph_search(framing, trie, lower, 107700 + offset)
        cases[framing] = {"branch_bound": lower, "prior_exposure": True, **result}
        print(framing, lower, min(result["attempts"]), len(result["attempts"]))
    record = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "helper_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open", "frames": cases}
    (HERE / "result.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
