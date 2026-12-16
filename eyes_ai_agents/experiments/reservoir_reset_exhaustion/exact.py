import hashlib
import json
from pathlib import Path
import sys
import time

import z3

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.reservoir_reset_exhaustion.run import compile_constraints
from experiments.release_head_words.run import physical

files=["data/corpus.json","experiments/release_head_words/hidden.json",
       "experiments/xgak_policy_closure/result.json","experiments/reservoir_reset_exhaustion/EXACT_PLAN.md",
       "experiments/reservoir_reset_exhaustion/exact.py","experiments/reservoir_reset_exhaustion/run.py",
       "experiments/release_head_words/run.py"]


def solve(rows,groups,possible,timeout):
    available=sum(1<<v for v in possible)
    records,equal,distinct=compile_constraints(rows,groups,available)
    parent=list(range(len(records)))
    def root(i):
        while parent[i]!=i:
            i=parent[i]
        return i
    for g in equal:
        for i in g[1:]:
            parent[root(i)]=root(g[0])
    domains={}
    for i,(_,mask,_,_) in enumerate(records):
        r=root(i)
        domains[r]=domains.get(r,available)&mask
    solver=z3.Solver()
    solver.set(timeout=timeout*1000)
    enabled={v:z3.Bool(f"a{v}") for v in possible}
    options={r:{v:z3.Bool(f"p{r}_{v}") for v in possible if mask>>v&1}
             for r,mask in domains.items()}
    for group in options.values():
        if group:
            solver.add(z3.PbEq([(x,1) for x in group.values()],1))
            solver.add(*(z3.Implies(x,enabled[v]) for v,x in group.items()))
        else:
            solver.add(False)
    for i,(first,_,previous,_) in enumerate(records):
        group=options[root(i)]
        if first&available:
            v=first.bit_length()-1
            solver.add(z3.Implies(enabled[v],group.get(v,z3.BoolVal(False))))
        sources={root(j) for j in previous}
        for v,x in group.items():
            if first==1<<v:
                continue
            if root(i) not in sources:
                solver.add(z3.Implies(x,z3.Or(*(options[r][v] for r in sources if v in options[r]))))
    for a,b in distinct:
        x,y=options[root(a)],options[root(b)]
        solver.add(*(z3.Or(z3.Not(x[v]),z3.Not(y[v])) for v in x.keys()&y.keys()))
    start=time.monotonic()
    status=solver.check()
    result=dict(status=str(status),seconds=time.monotonic()-start,classes=len(domains),
                choices=sum(map(len,options.values())))
    if status==z3.unknown:
        result["reason"]=solver.reason_unknown()
    if status==z3.sat:
        m=solver.model()
        active={v for v,x in enabled.items() if z3.is_true(m.eval(x,model_completion=True))}
        chosen={r:next(v for v,x in g.items() if z3.is_true(m.eval(x,model_completion=True)))
                for r,g in options.items()}
        paths={n:[] for n in rows}
        for i,(_,_,_,(n,t)) in enumerate(records):
            assert len(paths[n])==t-1
            paths[n].append(chosen[root(i)])
        width=max(set(possible)|{v for row in rows.values() for v in row})+1
        result.update(active=sorted(active),paths=paths,replay=physical(rows,paths,active,width))
    return result


def main():
    assert solve({"a":[0,1,0]},[],[0],5)["status"]=="sat"
    assert solve({"a":[0,1],"b":[0,2]},[],[0],5)["status"]=="unsat"
    corpus,h,p=[json.loads((ROOT/f).read_bytes()) for f in files[:3]]
    rows={n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    results={}
    for policy in p["policies"]:
        name=policy["name"]
        if name not in h["results"] or name=="caboose":
            continue
        possible=sorted(set(range(83))-set(h["results"][name]["hidden"]))
        result=solve(rows,policy["groups"],possible,30)
        print(name,result["status"],result["seconds"],result.get("replay",{}).get("status"),flush=True)
        results[name]=result
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
    (HERE/"exact.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
