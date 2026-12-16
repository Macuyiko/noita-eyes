import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(path):
    return json.loads((root / path).read_bytes())

report = load("experiments/relative_support_gap/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
policy = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
split, = [a for a in load("experiments/single_group_repairs/result.json")["answers"]
          if a["common"]["status"] == "NO_COLLISION"]
policy["retained"] = [g for i, g in enumerate(policy["full139"]) if i != split["group"]] + split["parts"]
for name, cases in report["answers"].items():
    label = {(n, t + 1): i for i, g in enumerate(policy[name]) for n, t in g}
    case, = cases
    a, b, d, lo, hi, start, stop = case["windows"]
    assert all(label[a, t] == label[b, t + d] for t in [*range(lo, hi), *range(start, stop)])
    assert case["gaps"] == [t for t in range(hi, start)
                            if label.get((a, t)) is None or label[a, t] != label.get((b, t + d))]
    left = [(rows[a][t], rows[b][t + d]) for t in range(lo, hi)]
    right = [(rows[a][t], rows[b][t + d]) for t in range(start, stop)]
    forced = set()
    for x, y in left:
        for p, q in right:
            if x == p and y != q or y == q and x != p:
                forced.update((x, p))
    assert forced == set(case["changed"])
    assert len(forced) > 3 * len(case["gaps"])
print("PASS: independent pairwise changed-source certificates")
