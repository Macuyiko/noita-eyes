import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(path):
    return json.loads((root / path).read_bytes())

report = load("experiments/shared_extra_pair/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
policies = {p["name"]: p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]}
splits = load("experiments/single_group_repairs/result.json")["answers"]
retained, = [a for a in splits if a["common"]["status"] == "NO_COLLISION"]
policies["retained"] = [g for i, g in enumerate(policies["full139"])
                        if i != retained["group"]] + retained["parts"]


def new(n, raw):
    return rows[n][raw] not in rows[n][1:raw]


for name, outcome in report["policies"].items():
    groups = [[(n, t + 1) for n, t in g] for g in policies[name]]
    forced = {i for i, g in enumerate(groups) if any(
        sum(m == n and t > 1 and new(m, t) for m, t in g) >= 2 for n in rows)}
    assert forced == set(map(int, outcome["mandatory"]))
    for n, items in outcome["forced"].items():
        expected = {(i, t, rows[n][t]) for i in forced for m, t in groups[i] if m == n and new(m, t)}
        assert expected == set(map(tuple, items))
    assert len(outcome["forced"]["E3"]) == 14
print("PASS: raw first hits and common support lower bound")
