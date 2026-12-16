from itertools import combinations_with_replacement
import hashlib
import json
from pathlib import Path
import sys

import z3

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root))
from experiments.active_slot_involution.run import hidden_cards

files=["data/corpus.json","experiments/xgak_policy_closure/result.json",
       "experiments/active_slot_involution/run.py","experiments/involution_construction/PAIRS_PLAN.md",
       "experiments/involution_construction/pairs.py"]
corpus,policy=[json.loads((root/p).read_bytes()) for p in files[:2]]
rows={n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
groups=next(p["groups"] for p in policy["policies"] if p["name"]=="P4")
possible=set(range(83))-set(hidden_cards(rows,groups))
allowed={v:possible.copy() for v in possible}
conditions=set()
for group in groups:
    for n,t in group:
        v=rows[n][t]
        if v not in possible or rows[n].index(v)!=t:
            continue
        for m,u in group:
            w=rows[m][u]
            across=(t-u)%2
            if across:
                allowed[v]&=set(rows[m][:u+1])
            if w in possible and rows[m].index(w)==u and (v!=w or across):
                conditions.add((v,w,across))
edges={(a,b):z3.Bool(f"e{a}_{b}") for a,b in combinations_with_replacement(sorted(possible),2)
       if a in allowed[b] and b in allowed[a]}
incidence={v:[f for e,f in edges.items() if v in e] for v in possible}
enabled={v:z3.Or(*flags) for v,flags in incidence.items()}
rules=[enabled[66]]+[z3.AtMost(*flags,1) for flags in incidence.values() if flags]
for a,b,across in conditions:
    flag=edges.get(tuple(sorted((a,b))),z3.BoolVal(False)) if across else z3.BoolVal(False)
    rules.append(z3.Implies(z3.And(enabled[a],enabled[b]),flag))
active=z3.Sum(*(z3.If(x,1,0) for x in enabled.values()))
swaps=z3.Sum(*(z3.If(f,1,0) for (a,b),f in edges.items() if a!=b))
out={}
for name in ("one_pair","thirty_heads"):
    solver=z3.Optimize()
    solver.set(timeout=5000)
    extra=swaps<=1 if name=="one_pair" else active==30
    solver.add(*rules,extra)
    goal=solver.maximize(active) if name=="one_pair" else solver.minimize(swaps)
    status=solver.check()
    r=dict(status=str(status))
    if status==z3.sat:
        assert solver.upper(goal).as_long()==solver.lower(goal).as_long()
        v=solver.lower(goal).as_long()
        m=solver.model()
        chosen=[e for e,x in edges.items() if z3.is_true(m.eval(x,model_completion=True))]
        proof=z3.Solver()
        proof.set(timeout=5000)
        proof.add(*rules,extra,active>v if name=="one_pair" else swaps<v)
        r.update(value=v,edges=chosen,better=str(proof.check()))
    print(name,r,flush=True)
    out[name]=r
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"pairs.json").write_text(json.dumps(dict(hashes=hashes,results=out),indent=2)+"\n")
