from collections import defaultdict
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here / "result.json").read_bytes())
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = json.loads((root / "data/corpus.json").read_bytes())["full"]
assert len(report["results"]) == 375
for row in report["results"]:
    for a, b in list(row["fixed"].values()) + [x[1] for x in row["switches"]]:
        for n,t,slot in (a,b):
            assert rows[n][t] == slot and rows[n].index(slot, 1) == t
        assert a[2] != b[2]
first = {(n,v): row.index(v,1) for n,row in rows.items() for v in set(row[1:])}
policies = json.loads((root / "experiments/xgak_policy_closure/result.json").read_bytes())
for policy in policies["policies"]:
    if policy["name"] not in ("full139", "P4", "P4_data"):
        continue
    widths = []
    conflicts = 0
    found = False
    for g in policy["groups"]:
        slots = set()
        by_panel = defaultdict(set)
        for n, t in g:
            v = rows[n][t+1]
            if first[n,v] == t+1:
                slots.add(v)
                by_panel[n,first.get((n,27),len(rows[n])) < t+1].add(v)
        widths.append(len(slots))
        conflicts += any(len(v)>1 for v in by_panel.values())
        if ["E3",1] in g and ["E3",76] in g:
            assert by_panel["E3",False] >= {5,64}
            found = True
    assert found and sum(w>1 for w in widths)==64 and max(widths)==5 and conflicts==12
print("PASS stored certificates, first-appearance widths, and same-panel phase obstruction")
