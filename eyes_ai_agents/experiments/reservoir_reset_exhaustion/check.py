from collections import defaultdict
import hashlib
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
files=["data/corpus.json","experiments/xgak_policy_closure/result.json",
       "experiments/reservoir_reset_exhaustion/exact.json",
       "experiments/reservoir_reset_exhaustion/AUDIT_PLAN.md","experiments/reservoir_reset_exhaustion/check.py"]
corpus,policy,exact=[json.loads((root/p).read_bytes()) for p in files[:3]]
rows={n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
for p,h in exact["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
results={}
for name,c in exact["results"].items():
    assert c["status"]=="sat" and c["replay"]["status"]=="replay"
    active=set(c["active"])
    paths=c["paths"]
    actual_prefix,actual_pair,demand=defaultdict(set),defaultdict(set),defaultdict(list)
    heads={}
    branches=defaultdict(dict)
    used=set()
    for n,row in rows.items():
        deck=list(range(83))
        for t,(head,slot,v) in enumerate(zip(paths[n],c["replay"]["routes"][n],row,strict=True)):
            assert head in active and slot not in active and deck[head]==v
            deck[head],deck[slot]=deck[slot],deck[head]
            used.add(head)
            prefix=tuple(row[:t+1])
            assert heads.setdefault(prefix,head)==head
            assert branches[prefix[:-1]].setdefault(v,head)==head
            actual_prefix[prefix].add(slot)
            actual_pair[(row[t-1] if t else -1,v)].add(slot)
            following=next((j for j in range(t+1,len(row)) if paths[n][j]==head),None)
            if following is not None:
                demand[prefix].append([n,t+1,following+1,row[following]])
    assert used==active
    assert all(len(set(b.values()))==len(b) for b in branches.values())
    g=next(p["groups"] for p in policy["policies"] if p["name"]==name)
    assert all(len({paths[n][t] for n,t in group})==1 for group in g)
    conflicting=[v for v in demand.values() if len({x[-1] for x in v})>1]
    prefix_conflicts=sum(len(x)>1 for x in actual_prefix.values())
    pair_conflicts=sum(len(x)>1 for x in actual_pair.values())
    assert prefix_conflicts==c["replay"]["prefix_conflicts"]
    assert pair_conflicts==c["replay"]["pair_conflicts"]
    results[name]=dict(heads=sorted(active),prefix_conflicts=prefix_conflicts,pair_conflicts=pair_conflicts,
                       incompatible_loads=conflicting)
    print(name,len(active),prefix_conflicts,pair_conflicts,len(conflicting),flush=True)
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"audit.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
