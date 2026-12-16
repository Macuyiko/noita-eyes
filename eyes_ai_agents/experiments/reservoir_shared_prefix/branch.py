from collections import defaultdict
import hashlib
import json
from pathlib import Path
import time

import z3

here=Path(__file__).resolve().parent
root=here.parents[1]
files=["data/corpus.json","experiments/release_head_words/hidden.json",
       "experiments/xgak_policy_closure/result.json",
       "experiments/reservoir_shared_prefix/BRANCH_PLAN.md","experiments/reservoir_shared_prefix/branch.py"]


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
    return dict(status=str(status),seconds=time.monotonic()-started,branches=branch_count,
                assertions=len(solver.assertions()),reason=solver.reason_unknown() if status==z3.unknown else None)


def main():
    assert test({"a":[0,1],"b":[0,2]},[],[0,2],5)["status"]=="sat"
    assert test({"a":[0,1],"b":[0,2]},[],[0],5)["status"]=="unsat"
    corpus,hidden,policies=[json.loads((root/p).read_bytes()) for p in files[:3]]
    rows={n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    results={}
    for p in policies["policies"]:
        name=p["name"]
        if name not in ("full139","P4","P4_data"):
            continue
        possible=set(range(83))-set(hidden["results"][name]["hidden"])
        result=test(rows,p["groups"],possible,45)
        results[name]=result
        print(name,result,flush=True)
    hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
    (here/"branch.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
