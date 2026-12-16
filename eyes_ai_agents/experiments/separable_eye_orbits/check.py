from collections import Counter
import hashlib
from itertools import permutations, product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/separable_eye_orbits/result.json")
packing = load("experiments/separable_eye_orbits/packing_result.json")
for result in (report, packing):
    for p, digest in result["hashes"].items():
        assert hashlib.sha256((root / p).read_bytes()).hexdigest() == digest
counts = report["counts"]
assert len({tuple(sorted(row)) for row in counts}) == 3
perms = list(permutations(range(5)))
choices = [[p for p in perms if all(row[v] == row[p[v]] for v in range(5))] for row in counts]
expected = {tuple(perm) for perm in product(*choices)}
assert len(expected) == 432
assert all(axis == [0, 1, 2] for axis, _ in report["transformations"])
assert {tuple(map(tuple, per)) for _, per in report["transformations"]} == expected
point = lambda c: (c // 25, c // 5 % 5, c % 5)
for orbit in report["orbits"]:
    card = orbit[0]
    a, b, c = point(card)
    actual = {25 * x[a] + 5 * y[b] + z[c] for x, y, z in expected}
    assert set(orbit) == actual
assert sorted(c for orbit in report["orbits"] for c in orbit) == list(range(83))
assert set(map(int, packing["cases"])) == {i for i, b in enumerate(report["independent"]["switched"]) if not b}
for result in packing["cases"].values():
    assert result["status"] == "sat"
    totals = [Counter() for _ in report["orbits"]]
    for i, load in zip(result["assignment"], result["loads"], strict=True):
        totals[i].update(load)
    assert all(max(c.values(), default=0) <= len(orbit) for c, orbit in zip(totals, report["orbits"]))
print("PASS: exhaustive slice stabilizer, physical orbits and saved capacity witnesses")
