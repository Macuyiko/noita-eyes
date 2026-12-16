import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_reads.run import runs


def load(p):
    return json.loads((ROOT / p).read_bytes())


corpus = load("data/corpus.json")
rows = {n: corpus["full"][n] for n in corpus["names"]}
for policy in load("experiments/xgak_policy_closure/result.json")["policies"]:
    for a, b, lo, hi, delta in runs(rows, policy["groups"]):
        if min(lo, lo + delta) < 2:
            continue
        x, y = rows[a][lo - 1], rows[b][lo + delta - 1]
        for t in range(lo, hi):
            p, q = rows[a][t], rows[b][t + delta]
            if (x == p) != (y == q):
                print(policy["name"], a, b, lo, hi, delta, lo - 1, t, (x, y), (p, q))
result = load("experiments/common_destination/result.json")
expected = {"full139": "COLLISION", "P4": "NO_COLLISION", "P4_data": "COLLISION"}
assert {p: item["result"]["status"] for p, item in result["policies"].items()} == expected
for path, digest in result["hashes"].items():
    import hashlib
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest

policies = load("experiments/xgak_policy_closure/result.json")["policies"]
for name in ("full139", "P4_data"):
    groups = next(p["groups"] for p in policies if p["name"] == name)
    equalities = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    assert all(equalities["E4", raw - 1] == equalities["W4", raw + 2]
               for raw in range(68, 91))
assert rows["E4"][67] == rows["E4"][90] == rows["W4"][70] == 26
assert rows["W4"][93] == 21
