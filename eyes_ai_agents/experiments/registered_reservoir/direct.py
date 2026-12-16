from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
import time
import z3

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.reservoir_shared_prefix.run import tree,needed,replay
FILES=["data/corpus.json","experiments/registered_reservoir/construct.json",
       "experiments/reservoir_shared_prefix/branch.py","experiments/reservoir_shared_prefix/run.py",
       "experiments/registered_reservoir/DIRECT_PLAN.md","experiments/registered_reservoir/direct.py"]


def test(rows,groups,possible,seconds):
    solver=z3.Solver()
    solver.set(timeout=seconds*1000)
    vars={}
    prev=defaultdict(dict)
    for n,row in rows.items():
        for t,v in enumerate(row):
            prefix=tuple(row[:t])
            same=prefix+(v,)
            if same not in vars:
                h=z3.BitVec(f"h{len(vars)}",7)
                vars[same]=h
                allowed=sorted(set(same).intersection(possible))
                solver.add(z3.Or(*(h==x for x in allowed)))
            prev[prefix].setdefault(v,[]).append((n,t))
    active={v:z3.Bool(f"live{v}") for v in possible}
    paths={n:[vars[tuple(row[:t+1])] for t in range(len(row))] for n,row in rows.items()}
    for h in vars.values():
        for v in possible:
            solver.add(z3.Implies(h==v,active[v]))
    for n,row in rows.items():
        for t,v in enumerate(row):
            earlier=max((i for i in range(t) if row[i]==v),default=-1)
            release=z3.Or(*(paths[n][j]==paths[n][t] for j in range(earlier+1,t)))
            if earlier<0 and v in active:
                solver.add(z3.If(active[v],paths[n][t]==v,release))
            else:
                solver.add(release)
    for g in groups:
        n,t=g[0]
        solver.add(*(paths[n][t]==paths[m][u] for m,u in g[1:]))
    sentinel=z3.BitVecVal(83,7)
    branch_count=0
    for prefix,children in prev.items():
        if len(children)<2:
            continue
        branch_count+=1
        t=len(prefix)
        solver.add(z3.Distinct(*(vars[prefix+(v,)] for v in children)))
        members=[n for cells in children.values() for n,_ in cells]
        for v in possible:
            load=z3.BitVec(f"next{branch_count}_{v}",7)
            for n in members:
                demand=sentinel
                for j in range(len(rows[n])-1,t-1,-1):
                    demand=z3.If(paths[n][j]==v,z3.BitVecVal(rows[n][j],7),demand)
                solver.add(z3.Or(demand==sentinel,demand==load))
    started=time.monotonic()
    status=solver.check()
    out=dict(status=str(status),seconds=time.monotonic()-started,branches=branch_count,
             assertions=len(solver.assertions()),reason=solver.reason_unknown() if status==z3.unknown else None)
    if status==z3.sat:
        model=solver.model()
        heads={(n,t):model.eval(h).as_long() for n,path in paths.items() for t,h in enumerate(path)}
        live={v for v,x in active.items() if z3.is_true(model.eval(x,model_completion=True))}
        prefixes,future=tree(rows)
        demands=needed(rows,heads,prefixes)
        assert all(len({x[3] for x in items})<=1 for items in demands.values())
        out.update(active=sorted(live),heads={n:[heads[n,t] for t in range(len(row))] for n,row in rows.items()},
                   replay=replay(rows,heads,live,prefixes,future,demands))
    return out


corpus,prior=[json.loads((ROOT/f).read_bytes()) for f in FILES[:2]]
rows={n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027 and len(prior["domain"])==10
result=test(rows,prior["groups"],set(prior["domain"]),25)
print(result["status"],result.get("active"),result.get("replay",{}).get("status"),flush=True)
hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
(HERE/"direct.json").write_text(json.dumps(dict(hashes=hashes,result=result),indent=2)+"\n")
