import hashlib
import json
from collections import defaultdict
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
main=json.loads((here/"result.json").read_bytes())
branch=json.loads((here/"branch.json").read_bytes())
for report in (main,branch):
    for p,h in report["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows={n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
assert sum(map(len,rows.values()))==1027
children=defaultdict(set)
for n,row in rows.items():
    for t,v in enumerate(row):
        children[tuple(row[:t])].add(v)
branch_points=sorted((len(p),sorted(v)) for p,v in children.items() if len(v)>1)
assert branch_points==[(2,[48,49]),(5,[2,23,69]),(9,[2,78]),(20,[33,60,77]),(24,[29,69,80])]
for name in ("full139","P4","P4_data"):
    assert main["results"][name]["status"]==branch["results"][name]["status"]=="unsat"
    assert branch["results"][name]["branches"]==len(branch_points)
    assert all(main["results"][name]["history"])
print("PASS hash and branch audit; both independent encodings exclude all three policies")
