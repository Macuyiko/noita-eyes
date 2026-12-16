import hashlib
import json
from pathlib import Path
from itertools import product

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def movement(before, after):
    moved = {}
    for (x, y, t), (u, v, w) in product(before, after):
        if (x == u) != (y == v):
            moved.setdefault(x, [t, w])
            moved.setdefault(u, [t, w])
    return moved


def main():
    assert set(movement([(0, 1, 0)], [(2, 1, 1)])) == {0, 2}
    assert movement([(0, 1, 0)], [(0, 1, 1)]) == {}
    files = ["data/corpus.json", "experiments/three_panel_seam/result.json"]
    corpus, bridge = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    before, = [w for w in bridge["left"] if w[:2] == ["W4", "E5"]]
    after, = [w for w in bridge["right"] if w[:2] == ["W4", "E5"]]

    def pairs(window):
        a, b, lo, hi, d = window
        return [(rows[a][t], rows[b][t + d], t) for t in range(lo, hi)]

    moved = movement(pairs(before), pairs(after))
    left = (before[3], before[3] + before[4])
    right = (after[2], after[2] + after[4])
    steps = sum(b - a for a, b in zip(left, right, strict=True))
    lower = max(0, (len(moved) - steps - 2 + 1) // 2)
    print("steps", steps, "moved", sorted(moved), "extra swaps >=", lower)
    files += ["experiments/w4_bridge_support/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, before=before,
        after=after, left=left, right=right, steps=steps, moved=moved, extra_swaps=lower)) + "\n")


if __name__ == "__main__":
    main()
