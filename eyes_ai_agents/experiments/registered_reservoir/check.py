import hashlib
import json
from collections import defaultdict
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
report=json.loads((here/"result.json").read_bytes())
direct=json.loads((here/"direct.json").read_bytes())
construct=json.loads((here/"construct.json").read_bytes())
for r in (report,direct,construct):
    for p,h in r["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows={n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
assert sum(map(len,rows.values()))==1027
first={(n,v):row.index(v) for n,row in rows.items() for v in set(row)}
for name,c in report["cases"].items():
    base=[]
    for a,i,b,j,L in c["windows"]:
        x,y=rows[a][i-1:i-1+L],rows[b][j-1:j-1+L]
        assert [x.index(v) for v in x]==[y.index(v) for v in y]
        base.extend([[(a,i+t-1),(b,j+t-1)] for t in range(L)])
    base.extend([[(n,s+t-1+2*(n=="W1" and t>=c["boundary"])) for n,s in
                 (("E2",45),("E2",80),("W1",40),("W1",70))] for t in range(24)])
    graph=defaultdict(set)
    for g in base:
        for v in g:
            graph[v].update(g)
    remaining=set(graph)
    components=set()
    hidden=set()
    while remaining:
        component={min(remaining)}
        old=set()
        while old!=component:
            old=component
            component=old.union(*(graph[c] for c in old))
        remaining-=component
        components.add(frozenset(component))
        for n,t in component:
            v=rows[n][t]
            if first[n,v]==t and any(first.get((m,v),len(rows[m]))>u for m,u in component):
                hidden.add(v)
    assert components=={frozenset(map(tuple,g)) for g in c["groups"]}
    assert hidden==set(c["hidden"])
for candidate in (direct["result"],construct["result"]):
    if candidate["status"]!="sat" or candidate["replay"]["status"]!="replay":
        continue
    active=set(candidate["active"])
    routes={}
    for n,row in rows.items():
        deck=list(range(83))
        prefix=()
        for v,a,b in zip(row,candidate["heads"][n],candidate["replay"]["routes"][n],strict=True):
            assert a in active and b not in active and deck[a]==v
            prefix+=(v,)
            assert routes.setdefault(prefix,b)==b
            deck[a],deck[b]=deck[b],deck[a]
    assert all(len({candidate["heads"][n][t] for n,t in g})==1 for g in construct["groups"])
print("PASS independent window, group, first-use, hash and any physical audits")
