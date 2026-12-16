import hashlib,json,os
from pathlib import Path
from pysat.solvers import Solver
from pysat.formula import IDPool
from unknown_guard_paths import make,circuit,src,rows,here

def solve(start,depth,budget):
    d=2;n=83;panels=[r[start:] for r in rows.values()]
    cls,h,root=make(start,d);endpoint=circuit(panels,h,root,cls,d)
    pool=IDPool(start_from=1+max(abs(v) for c in cls for v in c))
    yes=pool.id();cls.append([yes])
    flags=[pool.id() for i in range(n)];flags[0],flags[d]=endpoint
    seen={x for row in panels for x in row[:depth]}
    cache={}
    def either(xs):
        k=tuple(sorted(set(xs)-{-yes}))
        if yes in k:return yes
        if not k:return -yes
        if len(k)==1:return k[0]
        if k not in cache:
            z=cache[k]=pool.id()
            cls.extend([-p,z] for p in k)
            cls.append([-z,*k])
        return cache[k]
    def mux(g,a,b):
        if a==b:return a
        k=("m",g,a,b)
        if k not in cache:
            z=cache[k]=pool.id()
            cls.extend(([-g,-a,z],[-g,a,-z],[g,-b,z],[g,b,-z]))
        return cache[k]
    for row in panels:
        states={x:root[x].copy() for x in seen}
        for x in row[:depth]:
            v=states[x]
            cls.extend([-s,k] for s,k in zip(v,h))
            g=either(-either([-s,-k]) for s,k in zip(v,flags))
            for col in states.values():
                a,b=col[0],col[d]
                col[0]=mux(g,b,a);col[d]=mux(g,a,b)
                col.append(col.pop(0))
    with Solver(name="cadical195",bootstrap_with=cls) as solver:
        solver.conf_budget(budget)
        ok=solver.solve_limited()
        res=dict(start=start,depth=depth,budget=budget,status=ok,stats=solver.accum_stats(),clauses=len(cls))
        if ok:
            model=set(solver.get_model());heads={i for i,v in enumerate(h) if v in model};trigger={i for i,v in enumerate(flags) if v in model}
            loc=[next(i for i,v in enumerate(r) if v in model) for r in root]
            deck=sorted(range(83),key=loc.__getitem__)
            assert len(set(loc))==83
            assert all(((2-i if i in (0,2) and i in trigger else i)-1)%83 not in heads for i in heads)
            fits=[]
            for row in panels:
                state=deck.copy();length=0
                for x in row:
                    j=state.index(x)
                    if j not in heads:break
                    length+=1
                    if j in trigger:state[0],state[d]=state[d],state[0]
                    state=state[1:]+state[:1]
                fits.append(length)
            assert all(k>=min(depth,len(r)) for k,r in zip(fits,panels))
            res.update(fits=fits,heads=sorted(heads),trigger=sorted(trigger),deck=deck)
        return res
def job(args):
    record=solve(*args)
    print(args[:2],record["status"],record.get("fits"),flush=True)
    (here/f"guard_path_prefix_{args[0]}_{args[1]}.json").write_text(json.dumps(dict(result=record,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),here/"unknown_guard_arc.py",here/"unknown_guard_paths.py")})))
if __name__=="__main__":
    import sys
    from multiprocessing import Pool
    depths=[int(i) for i in sys.argv[1:]] or [12,25,40]
    with Pool(min(6,2*len(depths))) as p:p.map(job,[(s,d,30000) for s in (0,1) for d in depths])
