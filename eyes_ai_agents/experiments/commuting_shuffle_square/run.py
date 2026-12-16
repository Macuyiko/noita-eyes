from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_reads.run import runs


def square(maps):
    for (i, left), (j, right) in combinations(enumerate(maps), 2):
        for c in sorted(left.keys() & right.keys()):
            a, b = left[c][0], right[c][0]
            if a in right and b in left and right[a][0] != left[b][0]:
                return [i, j, c, left[c], right[c], right[a], left[b]]
    return None


def check(rows, groups, candidate=None):
    where = {(n, t + 1): i for i, group in enumerate(groups) for n, t in group}
    chosen = {} if candidate is None else {
        where["E4", t]: bit for t, bit in zip(candidate["cover"], candidate["partition"])
    }

    def gate(n, t):
        d = rows[n][t - 1] // candidate["place"] % 5
        return (candidate["mask"] >> d) & 1

    maps = []
    windows = []
    for a, b, lo, hi, delta in runs(rows, groups):
        images = {}
        for t in range(lo, hi):
            u = t + delta
            if where[a, t] in chosen and gate(a, t) != gate(b, u):
                continue
            x, y = rows[a][t], rows[b][u]
            assert x not in images or images[x][0] == y
            images[x] = (y, t, u)
        maps.append(images)
        windows.append([a, b, lo, hi, delta])
    witness = square(maps)
    return dict(windows=windows, witness=witness)


def main():
    shift = lambda k: {c: ((c + k) % 7, c, c) for c in range(7)}
    assert square([shift(1), shift(3)]) is None
    assert square([shift(1), {0: (1, 0, 0), 1: (0, 1, 1)}]) is not None
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json"]
    corpus, policy, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len, rows.values())) == 1036
    groups = {p["name"]: p["groups"] for p in policy["policies"]}
    fixed = {n: check(rows, groups[n]) for n in ("P4", "P4_data")}
    switched = [check(rows, groups["full139"], c) for c in prior["cases"]]
    print({n: (c["witness"], len(c["windows"])) for n, c in fixed.items()})
    print(Counter(c["witness"] is not None for c in switched))
    files += ["experiments/commuting_shuffle_square/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switched_reads/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, fixed=fixed, switched=switched)) + "\n")


if __name__ == "__main__":
    main()
