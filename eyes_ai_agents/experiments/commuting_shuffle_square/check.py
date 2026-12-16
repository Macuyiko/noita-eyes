import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]

def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/commuting_shuffle_square/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
groups = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}


def verify(policy, outcome, case=None):
    label = {(n, t + 1): i for i, group in enumerate(groups[policy]) for n, t in group}
    switched = {label["E4", raw] for raw in case["cover"]} if case else set()
    i, j, seed, a, b, c, d = outcome["witness"]
    for index, steps in [(i, [(seed, a), (b[0], d)]), (j, [(seed, b), (a[0], c)])]:
        n, m, lo, hi, delta = outcome["windows"][index]
        assert all(label[n, t] == label[m, t + delta] for t in range(lo, hi))
        for source, (target, t, u) in steps:
            assert lo <= t < hi and u == t + delta
            assert label[n, t] not in switched
            assert rows[n][t] == source and rows[m][u] == target
    assert c[0] != d[0]
    assert [seed, a[0], b[0], c[0], d[0]] == [56, 42, 19, 54, 13]


for name, outcome in report["fixed"].items():
    verify(name, outcome)
cases = load("experiments/previous_eye_gate/result.json")["cases"]
for case, outcome in zip(cases, report["switched"], strict=True):
    verify("full139", outcome, case)
print("PASS: one direct raw noncommuting square across all 34 cases")
