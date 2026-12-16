from collections import defaultdict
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

FILES=["data/corpus.json","experiments/release_head_words/hidden.json",
       "experiments/xgak_policy_closure/result.json",
       "experiments/reservoir_reset_exhaustion/run.py",
       "experiments/reservoir_shared_prefix/PLAN.md","experiments/reservoir_shared_prefix/run.py"]


def tree(rows):
    prefixes=defaultdict(list)
    future=defaultdict(set)
    for n,row in rows.items():
        for t in range(len(row)):
            p=tuple(row[:t+1])
            prefixes[p].append((n,t))
            future[p].update(row[t+1:])
    return prefixes,future


def needed(rows,heads,prefixes):
    next_use={}
    for n,row in rows.items():
        latest={}
        for t in range(len(row)-1,-1,-1):
            h=heads[n,t]
            if h in latest:
                next_use[n,t]=latest[h]
            latest[h]=t
    demands={p:[(n,t,next_use[n,t],rows[n][next_use[n,t]])
                for n,t in cells if (n,t) in next_use] for p,cells in prefixes.items()}
    return demands


def replay(rows,heads,active,prefixes,future,demands):
    width=max(set(active)|{v for r in rows.values() for v in r})+1
    hidden=set(range(width))-active
    states={():list(range(width))}
    route={}
    for p in sorted(prefixes,key=lambda x:(len(x),x)):
        n,t=prefixes[p][0]
        h=heads[n,t]
        deck=states[p[:-1]][:]
        if deck[h]!=p[-1]:
            return dict(status="wrong_card",cell=[n,t+1],expected=p[-1],actual=deck[h])
        if demands[p]:
            values={x[3] for x in demands[p]}
            assert len(values)==1
            b=deck.index(next(iter(values)))
            if b not in hidden:
                return dict(status="load_active",cell=[n,t+1])
        else:
            free=[b for b in sorted(hidden) if deck[b] not in future[p]]
            if not free:
                return dict(status="no_filler",cell=[n,t+1])
            b=free[0]
        deck[h],deck[b]=deck[b],deck[h]
        states[p]=deck
        route[p]=b
    by_pair=defaultdict(set)
    for p,b in route.items():
        by_pair[p[-2] if len(p)>1 else -1,p[-1]].add(b)
    return dict(status="replay",routes={n:[route[tuple(row[:t+1])] for t in range(len(row))] for n,row in rows.items()},
                pair_conflicts=sum(len(x)>1 for x in by_pair.values()))


def solve(rows,groups,possible,seconds):
    mask=sum(1<<v for v in possible)
    records,equal,distinct=compile_constraints(rows,groups,mask)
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
            return dict(status="sat",active=sorted(active),heads={n:[heads[n,t] for t in range(len(row))]
                        for n,row in rows.items()},history=history,replay=physical)
        if len(history)%100==0:
            print("refinements",len(history),flush=True)


def main():
    toy=solve({"a":[0,1,0]},[],[0],5)
    assert toy["status"]=="sat" and toy["replay"]["status"]=="replay"
    assert solve({"a":[0,1],"b":[0,2]},[],[0],5)["status"]=="unsat"
    corpus,hidden,policy=[json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows={n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    results={}
    for p in policy["policies"]:
        name=p["name"]
        if name not in ("full139","P4","P4_data"):
            continue
        possible=sorted(set(range(83))-set(hidden["results"][name]["hidden"]))
        r=solve(rows,p["groups"],possible,45)
        print(name,r["status"],len(r["history"]),r.get("active"),r.get("replay",{}).get("status"),flush=True)
        results[name]=r
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
