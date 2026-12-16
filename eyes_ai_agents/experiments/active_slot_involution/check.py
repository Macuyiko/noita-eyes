from itertools import combinations,combinations_with_replacement
import hashlib
import json
from pathlib import Path

import z3

here=Path(__file__).resolve().parent
root=here.parents[1]
r=json.loads((here/"result.json").read_bytes())
c=json.loads((here/"capacity.json").read_bytes())
for report in (r,c):
    for p,h in report["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows={n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
p=json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]
first={(n,v):row.index(v) for n,row in rows.items() for v in set(row)}
for name,res in r["results"].items():
    groups=next(q["groups"] for q in p if q["name"]==name)
    hidden=set()
    for g in groups:
        for a,b in combinations(g,2):
            for (n,t),(m,u) in ((a,b),(b,a)):
                v=rows[n][t]
                if t%2==u%2 and first[n,v]==t and first.get((m,v),len(rows[m]))>u:
                    hidden.add(v)
    assert hidden==set(map(int,res["hidden"])) and len(hidden)==47
    heads=set(range(83))-hidden
    assert heads==set(res["candidates"])
    allowed={v:heads.copy() for v in heads}
    ties=set()
    for g in groups:
        for (n,t),(m,u) in ((a,b) for a in g for b in g):
            v,w=rows[n][t],rows[m][u]
            if v not in heads or first[n,v]!=t:
                continue
            if t%2!=u%2:
                allowed[v]&=set(rows[m][:u+1])
            if w in heads and first[m,w]==u and (v!=w or t%2!=u%2):
                ties.add((v,w,t%2!=u%2))
    edges={(v,w):z3.Bool(f"e{v}_{w}") for v,w in combinations_with_replacement(sorted(heads),2)
           if v in allowed[w] and w in allowed[v]}
    incidence={v:[x for e,x in edges.items() if v in e] for v in heads}
    active={v:z3.Or(*g) for v,g in incidence.items()}
    solver=z3.Solver()
    solver.set(timeout=15000)
    solver.add(active[66],*(z3.AtMost(*g,1) for g in incidence.values() if g))
    for v,w,across in ties:
        edge=edges.get(tuple(sorted((v,w))),z3.BoolVal(False))
        solver.add(z3.Implies(z3.And(active[v],active[w]),edge if across else z3.BoolVal(False)))
    mate={int(v):w for v,w in c["results"][name]["mate"].items()}
    assert all(w in allowed[v] and mate[w]==v for v,w in mate.items()) and 66 in mate
    assert all(across and mate[v]==w for v,w,across in ties if v in mate and w in mate)
    solver.add(z3.AtLeast(*active.values(),len(mate)+1))
    status=solver.check()
    assert status==z3.unsat,(name,status)
    print(name,"PASS independent mate matching bound",len(mate),flush=True)
