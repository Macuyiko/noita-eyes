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
       "experiments/active_slot_involution/run.py","experiments/release_head_words/hidden.json",
       "experiments/active_slot_involution/CAPACITY_PLAN.md","experiments/active_slot_involution/capacity.py"]
corpus,policy,fixed=[json.loads((root/p).read_bytes()) for p in (files[0],files[1],files[3])]
rows={n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
results={}
for p in policy["policies"]:
    name=p["name"]
    if name not in ("full139","P4","P4_data"):
        continue
    groups=p["groups"]
    hidden=hidden_cards(rows,groups)
    possible=sorted(set(range(83))-set(hidden))
    active={v:z3.Bool(f"a{v}") for v in possible}
    mate=z3.Function("mate",z3.BitVecSort(7),z3.BitVecSort(7))
    rules=[active[66]]
    for v in possible:
        pos=z3.BitVecVal(v,7)
        rules.append(z3.Implies(active[v],z3.Or(*(z3.And(active[w],mate(pos)==w) for w in possible))))
        rules.append(mate(mate(pos))==pos)
        if v in fixed["results"][name]["hidden"]:
            rules.append(z3.Implies(active[v],mate(pos)!=v))
    for g in groups:
        for n,t in g:
            v=rows[n][t]
            if v not in active or v in rows[n][:t]:
                continue
            pos=z3.BitVecVal(v,7)
            for m,u in g:
                w=rows[m][u]
                if t%2!=u%2:
                    prefix=sorted(set(rows[m][:u+1])&active.keys())
                    rules.append(z3.Implies(active[v],z3.Or(*(mate(pos)==w for w in prefix))))
                if w not in active or w in rows[m][:u]:
                    continue
                consequence=(mate(pos)==w) if t%2!=u%2 else z3.BoolVal(v==w)
                rules.append(z3.Implies(z3.And(active[v],active[w]),consequence))
    solver=z3.Optimize()
    solver.set(timeout=5000)
    solver.add(*rules)
    count=z3.Sum(*(z3.If(x,1,0) for x in active.values()))
    goal=solver.maximize(count)
    status=solver.check()
    result=dict(status=str(status))
    if status==z3.sat:
        model=solver.model()
        upper=solver.upper(goal).as_long()
        assert upper==solver.lower(goal).as_long()
        proof=z3.Solver()
        proof.set(timeout=5000)
        proof.add(*rules,z3.AtLeast(*active.values(),upper+1))
        check=proof.check()
        key={v:model.eval(mate(z3.BitVecVal(v,7))).as_long() for v,x in active.items()
             if z3.is_true(model.eval(x,model_completion=True))}
        assert len(key)==upper and all(key[w]==v for v,w in key.items())
        result.update(upper=upper,mate=key,upper_check=str(check))
    print(name,result,flush=True)
    results[name]=result
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"capacity.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
