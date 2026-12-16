import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(relative):
    return json.loads((ROOT / relative).read_bytes())


r = load("experiments/plaintext_toggle_gate/result.json")
for file, digest in r["hashes"].items():
    assert hashlib.sha256((ROOT / file).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
policy = load("experiments/xgak_policy_closure/result.json")
groups = [[(n, t + 1) for n, t in g] for g in
          next(x["groups"] for x in policy["policies"] if x["name"] == "full139")]
known = set().union(*map(set, groups))
assert len({(tuple(c["cover"]), tuple(c["partition"])) for c in r["cases"]}) == 32
for case in r["cases"]:
    selected = [next(g for g in groups if ("E4", t) in g) for t in case["cover"]]
    forced = set().union(*map(set, selected))
    assert sorted(t for n, t in forced if n == "E4" and 51 <= t < 98) == case["cover"]
    for mode in ("result", "active"):
        assert case[mode]["status"] == "SAT"
        ones = set(map(tuple, case[mode]["bits"]))

        def flips(n, t):
            return ((n, t) in ones) != ((n, t + 1) in ones)

        assert all((("E4", t) in ones) != (("E5", t + 1) in ones) for t in range(51, 99))
        assert all(len({flips(*x) for x in g}) == 1 for g in groups)
        assert all(flips(*g[0]) == flips(*h[0]) for i, g in enumerate(selected)
                   for j, h in enumerate(selected) if case["partition"][i] == case["partition"][j])
        if mode == "active":
            assert len({(n, 1) in ones for n in corpus["names"]}) == 1
            assert all(flips(*x) == (x in forced) for x in known)
    if case["partition"] == [0, 0, 0, 0]:
        prefix = {(n, t) for n, end in [("E4", 51), ("E5", 52)] for t in range(1, end)}
        assert len(forced & prefix) % 2 == 0
        candidates = prefix - known
        outside = [x for x in candidates if flips(*x)]
        assert len(outside) % 2 == 1
        print("eligible unassigned prefix cells", len(candidates))
        print(case["cover"], "known prefix parity", len(forced & prefix) % 2,
              "witness unknown prefix flips", sorted(outside))
print("PASS all 64 histories independently replayed")
