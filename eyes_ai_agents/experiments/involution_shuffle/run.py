from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.common_deck_reset.run import build
from experiments.switch_decoder.run import roots_from


def close_inverse(size, state_count, transitions, initial, limit=64):
    trace = list(initial)
    root = roots_from(initial, size * state_count + 2)
    parent = list(range(size * state_count + 2))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for node in range(len(parent)):
        parent[node] = root(node)
    edges = []
    for group in transitions:
        both = group + [(b, a) for a, b in group]
        # Forward/forward and backward/backward already hold in the
        # initial closure, but are needed after new constraints propagate.
        edges.extend(combinations(both, 2))
    for sweep in range(limit + 1):
        for state in range(state_count):
            seen = {}
            for card in range(size):
                node = state * size + card
                rep = find(node)
                if rep in seen:
                    return dict(status="COLLISION", collision=[seen[rep], node],
                                trace=trace[len(initial):], sweeps=sweep)
                seen[rep] = node
        if find(size * state_count) == find(size * state_count + 1):
            return dict(status="COLLISION", collision=[size * state_count, size * state_count + 1],
                        trace=trace[len(initial):], sweeps=sweep)
        if sweep == limit:
            break
        before = len(trace)
        for (a, b), (c, d) in edges:
            right = {find(c * size + j): j for j in range(size)}
            for i in range(size):
                j = right.get(find(a * size + i))
                if j is None:
                    continue
                x, y = b * size + i, d * size + j
                u, v = find(x), find(y)
                if u != v:
                    parent[u] = v
                    trace.append([x, y, [a, b, c, d, i, j]])
        if len(trace) == before:
            return dict(status="OPEN", trace=trace[len(initial):], sweeps=sweep + 1)
    return dict(status="UNKNOWN_CAP", trace=trace[len(initial):], sweeps=limit)


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/common_deck_reset/result.json",
             "experiments/common_deck_reset/prefix_result.json"]
    corpus, policies, candidates, reset, prefix = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    state = {cell: i for i, cell in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    groups = {p["name"]: p["groups"] for p in policies["policies"]}
    for after, expect in [([1, 0, 2], "OPEN"), ([1, 2, 0], "COLLISION")]:
        proof = [(card, 3 + after[card], None) for card in range(3)]
        assert close_inverse(3, 2, [[(0, 1)]], proof)["status"] == expect

    def test(policy, result, switch=None):
        merged, _ = build(rows, groups[policy], switch)
        assert result["status"] == "NO_COLLISION"
        transitions = [[(state[tuple(cell)], state[tuple(cell)] + 1) for cell in group]
                       for group in merged]
        return close_inverse(83, len(state), transitions, result["trace"])

    switched = [test("full139", initial, switch=case)
                for case, initial in zip(candidates["cases"], reset["switched"], strict=True)]
    fixed = {key: test(key.split("/")[0], initial) for key, initial in prefix["outcomes"].items()}
    print(Counter((r["status"], len(r["trace"])) for r in switched))
    print({key: (r["status"], len(r["trace"])) for key, r in fixed.items()})
    files += ["experiments/involution_shuffle/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/common_deck_reset/run.py", "experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, switched=switched, fixed=fixed),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
