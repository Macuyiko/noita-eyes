import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/separable_pair_contraction/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
shape = {(x // 25, x // 5 % 5, x % 5) for x in range(83)}
base = load("experiments/separable_eye_orbits/result.json")
counts = base["counts"]


def replay(answer, edges, buckets):
    points = {n: {int(c): tuple(p) for c, p in labels.items()}
              for n, labels in answer["points"].items()}
    assert all(len(p) == len(set(p.values())) and set(p.values()) <= shape for p in points.values())
    for g in buckets:
        assert len({tuple(counts[j][x] for j, x in enumerate(points[n][c]))
                    for n, c in g}) == 1
    for (a, b, pairs), maps in zip(edges, answer["perms"], strict=True):
        assert all(sorted(p) == list(range(5)) for p in maps)
        assert {tuple(p[x] for p, x in zip(maps, point)) for point in shape} == shape
        for x, y in pairs:
            assert tuple(p[c] for p, c in zip(maps, points[a][x])) == points[b][y]


replay(report["fixture"], [["a", "b", [(0, 1), (1, 2), (2, 0)]]], [])
rows = load("data/corpus.json")["full"]
policy = next(p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
labels = {(n, t + 1): i for i, group in enumerate(policy) for n, t in group}
candidates = load("experiments/previous_eye_gate/result.json")["cases"]
assert set(map(int, report["cases"])) == {i for i, x in enumerate(base["independent"]["switched"]) if not x}
for index, case in report["cases"].items():
    gate = candidates[int(index)]
    split = {labels["E4", t] for t in gate["cover"]}

    def choice(n, t):
        d = rows[n][t - 1] // gate["place"] % 5
        return bool(gate["mask"] & (1 << d))

    possible = {}
    for group in policy:
        for a, i in group:
            for b, j in group:
                if labels[a, i + 1] not in split or choice(a, i + 1) == choice(b, j + 1):
                    possible.setdefault((a, b), set()).add((rows[a][i + 1], rows[b][j + 1]))
    for a, b, pairs in case["edges"]:
        assert set(map(tuple, pairs)) <= possible[a, b]
    if case["answer"]["status"] == "sat":
        replay(case["answer"], case["edges"], case["buckets"])
    print(index, case["answer"]["status"], case["answer"].get("reason"))
print("PASS: planted coordinate maps, raw pair scope and any target witnesses")

previous = load("experiments/separable_exact_maps/result.json")
for index, case in report["cases"].items():
    assert case["edges"] == previous["cases"][index]["edges"]
    assert case["buckets"] == previous["cases"][index]["buckets"]
print("PASS: contracted and uncontracted tests use identical input constraints")
