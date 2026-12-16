import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/bridge_mandatory_slots/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
w, e = rows["W4"], rows["E5"]
left = list(zip(w[36:67], e[35:66]))
right = list(zip(w[71:101], e[69:99]))
assert w[67] == 21 and w[66] == 14 and e[66] == 34
assert (57, 34) in left
named = {14, 21, 57}
assert named == set(report["mandatory"].values())
forced = {c for x, y in left for u, v in right for c in (x, u)
          if (x == u) != (y == v)}
assert len(forced) == 15 and not forced & named
assert named <= {x for x, _ in left + right}
gap = len({y for _, y in left + right}) - len({x for x, _ in left + right})
assert gap == report["unbound_shortage"] == 2
assert report["footprint"] == len(forced | named) + gap == 20
assert 7 + 2 + 2 * (report["extra_swaps"] - 1) < 20 <= 7 + 2 + 2 * report["extra_swaps"]
print("PASS: raw slot identities and six-extra-swap bound")
