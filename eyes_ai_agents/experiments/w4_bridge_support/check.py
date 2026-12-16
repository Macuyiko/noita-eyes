import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/w4_bridge_support/result.json")
for file, digest in report["hashes"].items():
    assert hashlib.sha256((root / file).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
left, right = report["before"], report["after"]
assert (left, right) == (["W4", "E5", 36, 67, -1], ["W4", "E5", 71, 101, -2])
for source, (i, j) in report["moved"].items():
    assert 36 <= i < 67 and 71 <= j < 101
    x, y = rows["W4"][i], rows["E5"][i - 1]
    a, b = rows["W4"][j], rows["E5"][j - 2]
    assert int(source) in (x, a) and ((x == a) != (y == b))
policy = next(p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
split, = [a for a in load("experiments/single_group_repairs/result.json")["answers"]
          if a["common"]["status"] == "NO_COLLISION"]
groups = [g for i, g in enumerate(policy) if i != split["group"]] + split["parts"]
tag = {(n, t + 1): i for i, g in enumerate(groups) for n, t in g}
for a, b, lo, hi, d in (left, right):
    assert all(tag[a, t] == tag[b, t + d] for t in range(lo, hi))
assert report["left"] == [67, 66] and report["right"] == [71, 69]
assert len(report["moved"]) == 15 and report["steps"] == 7
assert report["extra_swaps"] == 3
print("PASS: 15 distinct moved cards, seven intervening reads and both raw alignments")
