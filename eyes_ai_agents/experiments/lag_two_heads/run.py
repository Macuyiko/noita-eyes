from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations
from experiments.involution_shuffle.run import close_inverse
from experiments.switch_decoder.run import roots_from


def ties(rows, mask):
    return [(n, t + 1, t + 2) for n, row in rows.items() for t in range(len(row) - 2)
            if row[t] == row[t + 2] and
            (mask >> (row[t] // 25) & 1) == (mask >> (row[t + 1] // 25) & 1)]


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/common_deck_reset/prefix_result.json", "experiments/involution_shuffle/result.json"]
    corpus, policy, prefix, inverse = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "P4")
    states = {(n, t): i for i, (n, t) in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    observed, _ = observations(rows, 83, [], {})
    toy = [0, 1, 2]
    seen = []
    for h in (0, 1, 1):
        seen.append(toy[h])
        toy[h], toy[2] = toy[2], toy[h]
    assert seen == [0, 1, 0] and ties({"toy": seen}, 0) == [("toy", 1, 2)]

    reports = {}
    for mask in (0, 16):
        key = f"P4/{mask}"
        links = ties(rows, mask)
        label_edges = [(states[tuple(group[0])], states[tuple(cell)], None)
                       for group in groups for cell in group[1:]]
        label_edges.extend((states[n, t], states[n, u], None) for n, t, u in links)
        label = roots_from(label_edges, len(states))
        classes = defaultdict(list)
        for n, row in rows.items():
            for t in range(len(row)):
                classes[label(states[n, t])].append((n, t))
        merged = [group for group in classes.values() if len(group) > 1]
        anchors = [(a, b) for a, b, _ in prefix["outcomes"][key]["trace"]]
        anchors += [(a, b) for a, b, _ in inverse["fixed"][key]["trace"]]
        anchors += [(observed(group[0]), observed(cell)) for group in merged for cell in group[1:]]
        forward = close(rows, merged, 83, anchors, [])
        backward = None
        if forward["status"] == "NO_COLLISION":
            updates = [[(states[cell], states[cell] + 1) for cell in group] for group in merged]
            backward = close_inverse(83, len(states), updates, forward["trace"])
        reports[key] = dict(links=links, groups=merged, forward=forward, inverse=backward)
        print(key, len(links), len(merged), sum(map(len, merged)), forward["status"],
              None if backward is None else backward["status"], flush=True)
    files += ["experiments/lag_two_heads/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("switch_decoder/run.py", "involution_shuffle/run.py",
                                          "switched_symbol_classes/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, reports=reports),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
