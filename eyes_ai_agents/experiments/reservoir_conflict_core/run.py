from collections import defaultdict
import hashlib
import json
from pathlib import Path

import z3

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES=["data/corpus.json","experiments/xgak_policy_closure/result.json",
       "experiments/release_head_words/hidden.json",
       "experiments/reservoir_conflict_core/PLAN.md","experiments/reservoir_conflict_core/run.py"]


def build(rows,groups,available):
    solver=z3.Solver()
    heads={}
    paths={}
    branch=defaultdict(dict)
    active={v:z3.Bool(f"a{v}") for v in available}
    for n,row in rows.items():
        path=[]
        last={}
        for t,eye in enumerate(row):
            prefix=tuple(row[:t])
            after=prefix+(eye,)
            if after not in heads:
                h=z3.BitVec(f"h{len(heads)}",7)
                heads[after]=h
                allowed=sorted(set(after)&available)
                solver.add(z3.Or(*(h==v for v in allowed)))
                solver.add(*(z3.Implies(h==v,active[v]) for v in allowed))
            h=heads[after]
            branch[prefix].setdefault(eye,[]).append(n)
            prior=last.get(eye,-1)
            release=z3.Or(*(h==x for x in path[prior+1:t]))
            solver.add(z3.If(active[eye],h==eye,release) if prior<0 and eye in active else release)
            path.append(h)
            last[eye]=t
        paths[n]=path
    flags={}
    for i,g in enumerate(groups):
        flag=z3.Bool(f"g{i}")
        n,t=g[0]
        solver.add(z3.Implies(flag,z3.And(*(paths[n][t]==paths[m][u] for m,u in g[1:]))))
        flags[f"g{i}"]=flag
    branch_depth={}
    sentinel=z3.BitVecVal(83,7)
    for j,(prefix,children) in enumerate((p,b) for p,b in branch.items() if len(b)>1):
        t=len(prefix)
        flag=z3.Bool(f"b{j}")
        flags[f"b{j}"]=flag
        branch_depth[f"b{j}"]=t
        solver.add(z3.Distinct(*(heads[prefix+(eye,)] for eye in children)))
        for v in available:
            target=z3.BitVec(f"b{j}_slot{v}",7)
            for n in [n for ls in children.values() for n in ls]:
                demand=sentinel
                for u in range(len(rows[n])-1,t-1,-1):
                    demand=z3.If(paths[n][u]==v,z3.BitVecVal(rows[n][u],7),demand)
                solver.add(z3.Implies(flag,z3.Or(demand==sentinel,demand==target)))
    return solver,flags,branch_depth


def forces(rows,g):
    labels=set()
    for n,t in g:
        v=rows[n][t]
        if v not in rows[n][:t] and any(rows[m][u]!=v and v not in rows[m][:u] for m,u in g):
            labels.add(v)
    return labels


def solve(rows,groups,hidden):
    available=set(range(83))-hidden
    solver,flags,depth=build(rows,groups,available)
    solver.set(timeout=30000)
    status=solver.check(*flags.values())
    if status!=z3.unsat:
        return dict(status=str(status),stage="initial")
    core={str(x) for x in solver.unsat_core()}
    original=sorted(core)
    retained={int(k[1:]) for k in core if k.startswith("g")}
    coverage=[forces(rows,g) for g in groups]
    needed=hidden-set().union(*(coverage[i] for i in retained))
    while needed:
        i=max(range(len(groups)),key=lambda j:(len(coverage[j]&needed),-j))
        assert coverage[i]&needed
        retained.add(i)
        needed-=coverage[i]
    for i in sorted(retained):
        if f"g{i}" not in core and set().union(*(coverage[j] for j in retained-{i}))==hidden:
            retained.remove(i)
    chosen=sorted(retained)
    recomputed=set().union(*(coverage[i] for i in chosen))
    assert recomputed==hidden
    branches=[depth[k] for k in sorted(core) if k.startswith("b")]
    reduced,rf,rd=build(rows,[groups[i] for i in chosen],set(range(83))-recomputed)
    reduced.set(timeout=30000)
    reduced.add(*(v if k.startswith("g") or rd[k] in branches else z3.Not(v) for k,v in rf.items()))
    final=reduced.check()
    return dict(status=str(final),stage="recheck",core=original,reduced=sorted(core),retained=chosen,branches=branches)


def main():
    corpus,p,h=[json.loads((ROOT/f).read_bytes()) for f in FILES[:3]]
    rows={n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    results={}
    for p in p["policies"]:
        name=p["name"]
        if name not in ("full139","P4","P4_data"):
            continue
        r=solve(rows,p["groups"],set(h["results"][name]["hidden"]))
        results[name]=r
        print(name,r["status"],r["stage"],len(r.get("retained",[])),r.get("branches"),flush=True)
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")


if __name__=="__main__":
    main()
