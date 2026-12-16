import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/bridge_cayley_distance/result.json")
for p, digest in report["hashes"].items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
bridge = load("experiments/three_panel_seam/result.json")
for left, right in zip(bridge["left"], bridge["right"], strict=True):
    answer = report["results"]["/".join(left[:2])]
    p, q = answer["witness"]
    inv = {v: i for i, v in enumerate(p)}
    unseen = set(range(83))
    cycles = []
    while unseen:
        path = []
        x = min(unseen)
        while x in unseen:
            unseen.remove(x)
            path.append(x)
            x = inv[q[x]]
        assert x == path[0]
        cycles.append(path)
    assert 83 - len(cycles) == answer["minimum"]
    for window, deck in zip((left, right), (p, q), strict=True):
        assert sorted(deck) == list(range(83))
        a, b, lo, hi, d = window
        assert all(deck[rows[a][t]] == rows[b][t + d] for t in range(lo, hi))
assert [report["results"][name]["minimum"] for name in ("E4/E5", "E4/W4", "W4/E5")] == [2, 4, 10]
print("PASS: raw maps and optimal-completion witnesses")
