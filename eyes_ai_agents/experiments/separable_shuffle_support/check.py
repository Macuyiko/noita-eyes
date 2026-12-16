import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/separable_shuffle_support/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
source = load("experiments/separable_eye_orbits/result.json")
limits = []
for axis in range(3):
    counts = [sum(x // (25, 5, 1)[axis] % 5 == v for x in range(83)) for v in range(5)]
    assert counts == source["counts"][axis]
    assert counts.count(0) <= 1
    limits.extend(2 * k for k in counts if k and counts.count(k) > 1)
assert min(limits) == report["minimum"] == 30
(a, b, c), expected = report["witness"]
actual = [x for x in range(83) if 25 * a[x // 25] + 5 * b[x // 5 % 5] + c[x % 5] != x]
assert actual == expected and len(actual) == report["minimum"]
assert sum(n for _, n in report["support"]) == 432
print("PASS: independent slice-size support lower bound and attaining move")
