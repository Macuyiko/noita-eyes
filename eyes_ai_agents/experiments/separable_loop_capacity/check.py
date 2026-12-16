import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/separable_loop_capacity/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
orbits = load("experiments/separable_eye_orbits/result.json")
actual = set()
for _, (a, b, c) in orbits["transformations"]:
    action = [25 * a[x // 25] + 5 * b[x // 5 % 5] + c[x % 5] for x in range(83)]
    actual.add(tuple(sum(action[x] == x for x in orbit) for orbit in orbits["orbits"]))
assert actual == set(map(tuple, report["signatures"]))
caps = report["capacities"]
assert caps == list(map(len, orbits["orbits"]))
for result in report["cases"].values():
    assert result["status"] == "sat"
    assignment = result["assignment"]
    assert set(assignment) == set(result["relevant"])
    for j, cap in enumerate(caps):
        for name in load("data/corpus.json")["names"]:
            assert sum(load.get(name, 0) for i, load in result["relevant"].items()
                       if assignment[i] == j) <= cap
    for r in result["requirements"]:
        fixed, moved = ([sum(v for i, v in r[key].items() if assignment[i] == j)
                         for j in range(len(caps))] for key in ("fixed", "moved"))
        assert any(all(f <= s <= k - m for f, s, k, m in zip(fixed, sign, caps, moved))
                   for sign in actual)
print("PASS: independent physical signatures and all loop-capacity witnesses")
