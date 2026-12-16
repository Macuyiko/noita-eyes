import hashlib
import json
from collections import defaultdict
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
r=json.loads((here/"result.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows={n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
p=json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())
h=json.loads((root/"experiments/release_head_words/hidden.json").read_bytes())
branches=defaultdict(set)
for n,row in rows.items():
    for t,v in enumerate(row):
        branches[tuple(row[:t])].add(v)
known_depths={len(k) for k,children in branches.items() if len(children)>1}
for name,c in r["results"].items():
    assert c["status"]=="unsat" and c["stage"]=="recheck"
    all_groups=next(x["groups"] for x in p["policies"] if x["name"]==name)
    groups=[all_groups[i] for i in c["retained"]]
    assert {int(x[1:]) for x in c["reduced"] if x.startswith("g")}<=set(c["retained"])
    assert set(c["branches"])<=known_depths
    hidden=set()
    for g in groups:
        for n,t in g:
            v=rows[n][t]
            if rows[n].index(v)!=t:
                continue
            for m,u in g:
                if v not in rows[m][:u+1]:
                    hidden.add(v)
    assert hidden==set(h["results"][name]["hidden"])
    print(name,"verified",len(groups),"groups",len(hidden),"forced hidden",c["branches"])
