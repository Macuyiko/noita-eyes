import hashlib
from itertools import permutations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def complete(left, right, size):
    universe = set(range(size))
    inv_left, inv_right = [{v: k for k, v in p.items()} for p in (left, right)]
    forced = {x for x in left.keys() & right.keys() if left[x] != right[x]}
    for y in inv_left.keys() & inv_right.keys():
        if inv_left[y] != inv_right[y]:
            forced.update((inv_left[y], inv_right[y]))
    free = sorted(universe - left.keys() - right.keys())
    targets = sorted(universe - inv_left.keys() - inv_right.keys())
    common = {x: y for mapping in (left, right) for x, y in mapping.items() if x not in forced}
    common.update(zip(free, targets))
    full = []
    for mapping in (left, right):
        completed = {**mapping, **common}
        completed.update(zip(sorted(universe - completed.keys()),
                             sorted(universe - set(completed.values())), strict=True))
        full.append([completed[x] for x in range(size)])
    lower = len(forced) + max(0, len(free) - len(targets))
    assert sum(a != b for a, b in zip(*full)) == lower
    return dict(forced=sorted(forced), free_sources=len(free), free_targets=len(targets),
                minimum=lower, completions=full)


def main():
    perms = list(permutations(range(3)))
    partials = [{i: p[i] for i in range(3) if mask >> i & 1}
                for p in perms for mask in range(8)]
    for left, right in product(partials, repeat=2):
        valid = [sum(x != y for x, y in zip(a, b)) for a, b in product(perms, repeat=2)
                 if all(a[x] == y for x, y in left.items())
                 and all(b[x] == y for x, y in right.items())]
        assert complete(left, right, 3)["minimum"] == min(valid)
    files = ["data/corpus.json", "experiments/three_panel_seam/result.json",
             "experiments/w4_bridge_support/result.json"]
    corpus, bridge, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036

    def pairs(w):
        a, b, lo, hi, d = w
        return {rows[a][t]: rows[b][t + d] for t in range(lo, hi)}

    result = {}
    for left, right in zip(bridge["left"], bridge["right"], strict=True):
        assert left[:2] == right[:2]
        key = "/".join(left[:2])
        result[key] = complete(pairs(left), pairs(right), 83)
        r = result[key]
        print(key, len(r["forced"]), r["free_sources"], r["free_targets"], r["minimum"])
    new = result["W4/E5"]["minimum"]
    extra = max(0, (new - prior["steps"] - 2 + 1) // 2)
    files += ["experiments/bridge_exact_disagreement/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, result=result,
        w4_extra_swaps=extra)) + "\n")


if __name__ == "__main__":
    main()
