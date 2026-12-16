import hashlib
from pathlib import Path
import json

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/bridge_exact_disagreement/result.json")
for p, digest in report["hashes"].items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
bridge = load("experiments/three_panel_seam/result.json")
for lw, rw in zip(bridge["left"], bridge["right"], strict=True):
    key = "/".join(lw[:2])
    result = report["result"][key]
    left, right = set(), set()
    for window, deck in zip((lw, rw), result["completions"], strict=True):
        a, b, lo, hi, d = window
        assert sorted(deck) == list(range(83))
        observed = {(rows[a][t], rows[b][t + d]) for t in range(lo, hi)}
        assert all(deck[x] == y for x, y in observed)
        if window == lw:
            left = observed
        else:
            right = observed
    inconsistent = {x for a, b in left for c, d in right for x in (a, c)
                    if (a == c) != (b == d)}
    source_count = 83 - len({x for x, _ in left | right})
    target_count = 83 - len({y for _, y in left | right})
    assert inconsistent == set(result["forced"])
    assert source_count == result["free_sources"] and target_count == result["free_targets"]
    assert len(inconsistent) + max(0, source_count - target_count) == result["minimum"]
    assert sum(a != b for a, b in zip(*result["completions"])) == result["minimum"]
assert report["result"]["W4/E5"]["minimum"] == 17 and report["w4_extra_swaps"] == 4
print("PASS: exact lower bounds and physical-label bijection completions")
