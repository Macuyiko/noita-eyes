from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

import z3

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/hidden_bank_partition/result.json",
         "experiments/hidden_bank_partition/PACK_PLAN.md","experiments/hidden_bank_partition/check.py"]
result = json.loads((root/files[1]).read_bytes())
for p,h in result["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = json.loads((root/files[0]).read_bytes())["full"]
labels = set(range(83))
assert set().union(*(set(r[1:]) for r in rows.values()))==labels
owners = {}
for group,hub in result["banks"]:
    for v in group:
        assert v not in owners
        owners[v] = hub
assert set(owners)==labels
for name,row in rows.items():
    deck = list(range(83))
    for head,eye in zip(result["paths"][name],row[1:],strict=True):
        assert deck[head]==eye
        hub = owners[eye]
        assert head!=hub and owners[head]==hub
        deck[head],deck[hub] = deck[hub],deck[head]
assert len({head for w in result["paths"].values() for head in w})==83-len(result["banks"])

repeat,prefix = defaultdict(set),defaultdict(set)
for row in rows.values():
    last = {}
    for i,v in enumerate(row[1:],1):
        start = last.get(v)
        target = prefix if start is None else repeat
        target[v].add(sum(1<<x for x in set(row[1 if start is None else start+1:i])))
        last[v] = i
small = []
minimum = [5]*83
counts = {}
for k in (2,3,4):
    before = len(small)
    for bank in combinations(range(83),k):
        mask = sum(1<<x for x in bank)
        if any(not mask&s for v in bank for s in repeat[v]):
            continue
        if not any(all(mask&s for s in prefix[v]) for v in bank):
            continue
        small.append(bank)
        for v in bank:
            minimum[v] = min(minimum[v],k)
    counts[str(k)] = len(small)-before
assert counts==result["counts"] and minimum==result["minimum"]
flags = [z3.Bool(f"small{i}") for i in range(len(small))]
solver = z3.Solver()
solver.set(timeout=20000)
for v in labels:
    subset = [flag for bank,flag in zip(small,flags,strict=True) if v in bank]
    if len(subset)>1:
        solver.add(z3.AtMost(*subset,1))
objective = [(flag,5-len(bank)) for bank,flag in zip(small,flags,strict=True)]
upper = result["upper"]
threshold = 5*upper-83
tried = []
while threshold>0:
    status = solver.check(z3.PbGe(objective,threshold))
    tried.append([threshold,str(status)])
    if status!=z3.unsat:
        break
    upper -= 1
    threshold = 5*upper-83
print("PASS independent enumeration and replay",counts,"packing",tried,"upper",upper)
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"packing.json").write_text(json.dumps(dict(hashes=hashes,tried=tried,upper=upper))+"\n")
