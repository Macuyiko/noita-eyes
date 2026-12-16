from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    files = ["data/corpus.json", "experiments/separable_eye_orbits/result.json",
             "experiments/previous_eye_global/result.json"]
    corpus, group, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    support = Counter()
    exemplar = {}
    for axes, maps in group["transformations"]:
        assert axes == [0, 1, 2]
        moved = [c for c in range(83) if (maps[0][c // 25], maps[1][c // 5 % 5],
                 maps[2][c % 5]) != (c // 25, c // 5 % 5, c % 5)]
        support[len(moved)] += 1
        exemplar.setdefault(len(moved), [maps, moved])
    states = [n for n in corpus["names"] for _ in rows[n]]
    def project(node):
        state, card = divmod(node, 83)
        return states[state], card
    checked = 0
    for case in prior["cases"]:
        for x, y, (kind, *reason) in case["trace"]:
            if kind == "transport":
                _, a, b = reason
                assert project(x) == project(a) and project(y) == project(b)
                checked += 1
    minimum = min(k for k in support if k)
    print("minimum nonidentity support", minimum, "transport links", checked)
    files += ["experiments/separable_shuffle_support/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes,
        minimum=minimum, support=sorted(support.items()), witness=exemplar[minimum],
        transport_links=checked)) + "\n")


if __name__ == "__main__":
    main()
