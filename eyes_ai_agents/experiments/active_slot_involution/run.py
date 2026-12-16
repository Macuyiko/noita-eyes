from collections import defaultdict
import hashlib
import json
from pathlib import Path
import time

import z3

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES=["data/corpus.json","experiments/xgak_policy_closure/result.json",
       "experiments/active_slot_involution/PLAN.md","experiments/active_slot_involution/run.py"]


def hidden_cards(rows,groups):
    forced={}
    for i,g in enumerate(groups):
        for n,t in g:
            v=rows[n][t]
            if v in rows[n][:t]:
                continue
            for m,u in g:
                if t%2==u%2 and v not in rows[m][:u+1]:
                    forced.setdefault(v,[i,[n,t+1],[m,u+1]])
    return forced


def decide(rows,groups,seconds):
    forced=hidden_cards(rows,groups)
    domain=sorted(set().union(*map(set,rows.values()))-set(forced))
    solver=z3.Solver()
    solver.set(timeout=seconds*1000)
    active={v:z3.Bool(f"a{v}") for v in domain}
    prefixes={}
    paths={}
    branches=defaultdict(dict)
    for n,row in rows.items():
        path=[]
        last={}
        for t,v in enumerate(row):
            prefix=tuple(row[:t])
            after=prefix+(v,)
            if after not in prefixes:
                h=z3.BitVec(f"h{len(prefixes)}",7)
                prefixes[after]=h
                candidates=sorted(set(after)&active.keys())
                solver.add(z3.Or(*(h==i for i in candidates)))
                solver.add(*(z3.Implies(h==i,active[i]) for i in candidates))
            h=prefixes[after]
            k=last.get(v,-1)
            released=z3.Or(*(h==x for x in path[k+1:t]))
            solver.add(z3.If(active[v],h==v,released) if k<0 and v in active else released)
            branches[prefix].setdefault(v,[]).append(n)
            path.append(h)
            last[v]=t
        paths[n]=path
    cross=[]
    for g in groups:
        phases={}
        for n,t in g:
            p=t%2
            if p in phases:
                solver.add(phases[p]==paths[n][t])
            else:
                phases[p]=paths[n][t]
        if len(phases)==2:
            cross.append((phases[0],phases[1]))
    sentinel=z3.BitVecVal(83,7)
    for i,(prefix,children) in enumerate((p,b) for p,b in branches.items() if len(b)>1):
        t=len(prefix)
        solver.add(z3.Distinct(*(prefixes[prefix+(v,)] for v in children)))
        for v in domain:
            load=z3.BitVec(f"b{i}_{v}",7)
            for n in [n for g in children.values() for n in g]:
                demand=sentinel
                for j in range(len(rows[n])-1,t-1,-1):
                    demand=z3.If(paths[n][j]==v,z3.BitVecVal(rows[n][j],7),demand)
                solver.add(z3.Or(demand==sentinel,demand==load))

    def check():
        start=time.monotonic()
        status=solver.check()
        return dict(status=str(status),seconds=time.monotonic()-start,
                    reason=solver.reason_unknown() if status==z3.unknown else None)

    relaxed=check()
    strict=None
    if relaxed["status"]!="unsat":
        mate=z3.Function("mate",z3.BitVecSort(7),z3.BitVecSort(7))
        for v in domain:
            slot=z3.BitVecVal(v,7)
            solver.add(z3.Implies(active[v],z3.Or(*(z3.And(mate(slot)==j,active[j]) for j in domain))))
            solver.add(mate(mate(slot))==slot)
        solver.add(*(mate(a)==b for a,b in cross))
        strict=check()
    return dict(hidden=forced,candidates=domain,cross_groups=len(cross),relaxed=relaxed,strict=strict)


def fixture():
    physical=list(range(4))
    moving=physical[:]
    turn=[1,0,2,3]
    heads=[0,0,1,1,0,0,1,0]
    row=[]
    for t,h in enumerate(heads):
        b=2+t%2
        out=physical[h]
        row.append(out)
        logical=turn[h] if t%2 else h
        assert moving[logical]==out
        physical[h],physical[b]=physical[b],physical[h]
        physical=[physical[i] for i in turn]
        moving[logical],moving[b]=moving[b],moving[logical]
        assert physical==([moving[i] for i in turn] if t%2==0 else moving)
    g=[[("A",i) for i,x in enumerate(heads) if x==h] for h in (0,1)]
    r=decide({"A":row},g,5)
    assert r["relaxed"]["status"]==r["strict"]["status"]=="sat"


def main():
    fixture()
    corpus,policy=[json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows={n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    results={}
    for p in policy["policies"]:
        if p["name"] not in ("full139","P4","P4_data"):
            continue
        r=decide(rows,p["groups"],20)
        print(p["name"],len(r["hidden"]),r["relaxed"],r["strict"],flush=True)
        results[p["name"]]=r
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")


if __name__=="__main__":
    main()
