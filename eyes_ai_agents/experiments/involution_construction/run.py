from itertools import combinations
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
from experiments.reservoir_shared_prefix.run import tree,needed,replay
from experiments.active_slot_involution.run import hidden_cards

FILES=["data/corpus.json","experiments/xgak_policy_closure/result.json",
       "experiments/active_slot_involution/capacity.json",
       "experiments/active_slot_involution/run.py","experiments/reservoir_reset_exhaustion/run.py",
       "experiments/reservoir_shared_prefix/run.py","experiments/involution_construction/PLAN.md",
       "experiments/involution_construction/run.py"]


def solve(rows,groups,possible,seconds):
    mask=sum(1<<v for v in possible)
    phase_groups=[[c for c in g if c[1]%2==phase] for g in groups for phase in (0,1)]
    records,equal,distinct=compile_constraints(rows,[g for g in phase_groups if g],mask)
    parent=list(range(len(records)))
    def root(i):
        while parent[i]!=i:
            i=parent[i]
        return i
    for group in equal:
        for i in group[1:]:
            parent[root(i)]=root(group[0])
    domains={}
    for i,(_,seen,_,_) in enumerate(records):
        r=root(i)
        domains[r]=domains.get(r,mask)&seen
    opts={r:{v:z3.Bool(f"p{r}_{v}") for v in possible if d>>v&1} for r,d in domains.items()}
    solver=z3.Solver()
    enabled={v:z3.Bool(f"a{v}") for v in possible}
    for g in opts.values():
        solver.add(z3.PbEq([(x,1) for x in g.values()],1) if g else z3.BoolVal(False))
        solver.add(*(z3.Implies(x,enabled[v]) for v,x in g.items()))
    cells={}
    for i,(first,_,previous,(n,t)) in enumerate(records):
        r=root(i)
        cells[n,t-1]=r
        g=opts[r]
        if first&mask:
            v=first.bit_length()-1
            solver.add(z3.Implies(enabled[v],g.get(v,z3.BoolVal(False))))
        source={root(j) for j in previous}
        if r not in source:
            for v,x in g.items():
                if first!=1<<v:
                    solver.add(z3.Implies(x,z3.Or(*(opts[s][v] for s in source if v in opts[s]))))
    for a,b in distinct:
        x,y=opts[root(a)],opts[root(b)]
        solver.add(*(z3.Or(z3.Not(x[v]),z3.Not(y[v])) for v in x.keys()&y.keys()))
    mates={v:z3.BitVec(f"m{v}",7) for v in possible}
    for v in possible:
        solver.add(z3.Implies(enabled[v],z3.Or(*(z3.And(mates[v]==w,enabled[w]) for w in possible))))
        for w in possible:
            solver.add(z3.Implies(z3.And(enabled[v],mates[v]==w),mates[w]==v))
    solver.add(z3.AtMost(*enabled.values(),30))
    for g in groups:
        phases={t%2:cells[n,t] for n,t in g}
        if len(phases)!=2:
            continue
        a,b=(opts[phases[p]] for p in (0,1))
        for v,x in a.items():
            solver.add(z3.Implies(x,z3.Or(*(z3.And(y,mates[v]==w) for w,y in b.items()))))
    prefixes,future=tree(rows)
    history=[]
    started=time.monotonic()
    while True:
        remaining=seconds-(time.monotonic()-started)
        if remaining<=0:
            return dict(status="unknown",reason="wall limit",history=history)
        solver.set(timeout=max(1,int(remaining*1000)))
        status=solver.check()
        if status!=z3.sat:
            return dict(status=str(status),reason=solver.reason_unknown() if status==z3.unknown else None,history=history)
        m=solver.model()
        active={v for v,x in enabled.items() if z3.is_true(m.eval(x,model_completion=True))}
        choices={r:next(v for v,x in g.items() if z3.is_true(m.eval(x,model_completion=True))) for r,g in opts.items()}
        heads={c:choices[r] for c,r in cells.items()}
        demands=needed(rows,heads,prefixes)
        new=[]
        for p,items in demands.items():
            for (a,t,u,x),(b,s,w,y) in combinations(items,2):
                if x==y:
                    continue
                h=heads[a,t]
                assert heads[b,s]==h
                must={cells[a,t],cells[a,u],cells[b,w]}
                between={cells[a,k] for k in range(t+1,u)}|{cells[b,k] for k in range(s+1,w)}
                solver.add(z3.Or(*(z3.Not(opts[r][h]) for r in sorted(must)),
                                 *(opts[r][h] for r in sorted(between) if h in opts[r])))
                new.append([a,t+1,u+1,b,s+1,w+1,h])
        history.append(len(new))
        if not new:
            physical=replay(rows,heads,active,prefixes,future,demands)
            return dict(status="sat",active=sorted(active),mate={v:m.eval(mates[v]).as_long() for v in active},heads={n:[heads[n,t] for t in range(len(row))]
                        for n,row in rows.items()},history=history,replay=physical)
        if len(history)%100==0:
            print("refinements",len(history),flush=True)


def main():
    toy=solve({"a":[0,1,0]},[[("a",0),("a",1),("a",2)]],[0],5)
    assert toy["status"]=="sat" and toy["replay"]["status"]=="replay"
    corpus,policy,cap=[json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows={n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    groups=next(p["groups"] for p in policy["policies"] if p["name"]=="P4")
    possible=sorted(set(range(83))-set(hidden_cards(rows,groups)))
    assert len(possible)==36 and cap["results"]["P4"]["upper"]==30
    result=solve(rows,groups,possible,60)
    print(result["status"],len(result["history"]),result.get("active"),result.get("replay",{}).get("status"),flush=True)
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,result=result),indent=2)+"\n")


if __name__=="__main__":
    main()
