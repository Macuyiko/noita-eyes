import joint_guarded_fit as fit
from pathlib import Path
from itertools import combinations
import hashlib,json
from pysat.solvers import Solver
m=fit.m
def build():
    cls=list(fit.cnf)
    for n,r in fit.j.tr.items():
        for v in r:
            cls.extend([-p,fit.h[i]] for i,p in enumerate(v))
    fullroot=dict(m.root)
    for x in set(range(83))-set(m.seen):
        opts=[]
        for i in range(83):
            p=fullroot[x,i]=m.pool.id();opts.append(p)
            cls.extend([-p,-fullroot[y,i]] for y in range(x) if (y,i) in fullroot and y not in m.seen)
            cls.extend([-p,-fullroot[y,i]] for y in m.seen)
        cls.append(opts)
        cls.extend([-a,-b] for a,b in combinations(opts,2))
    # Also enforce all label pairs in each slot without relying on iteration order.
    missing=sorted(set(range(83))-set(m.seen))
    for i in range(83):
        cls.extend([-fullroot[x,i],-fullroot[y,i]] for x,y in combinations(missing,2))
    occ=[set() for _ in range(83)]
    for row in m.rows.values():
        for t,x in enumerate(row[1:]):occ[x].add(t)
    for x,ts in enumerate(occ):
        for i in range(83):
            dist=min(i,(i-2)%83)
            cls.extend([-fullroot[x,i],fit.h[(i-t)%83]] for t in ts if t<=dist)
    return cls,fullroot
if __name__=="__main__":
    cls,variables=build()
    with Solver(name="cadical195",bootstrap_with=cls) as solver:
        solver.conf_budget(300000)
        ok=solver.solve_limited()
        print(ok,solver.accum_stats(),flush=True)
        result=dict(status=ok,stats=solver.accum_stats())
        if ok:
            model=set(solver.get_model());deck=[-1]*83
            for (x,i),p in variables.items():
                if p in model:deck[i]=x
            assert sorted(deck)==list(range(83))
            heads={i for i,v in enumerate(fit.h) if v in model}
            m.special={i for i,v in enumerate(fit.j.membership) if v in model}
            out=m.decode(deck)
            assert all(i in heads for n,k in m.training_lengths.items() for i in out[n][:k])
            assert all(((2 if i==0 else 0 if i==2 else i)-1)%83 not in heads if i in m.special else (i-1)%83 not in heads for i in heads)
            for n,row in m.rows.items():
                for t,x in enumerate(row[1:]):
                    i=deck.index(x)
                    if t<=min(i,(i-2)%83):assert out[n][t]==(i-t)%83 and out[n][t] in heads
            result.update(deck=deck,special=sorted(m.special),heads=sorted(heads))
    (m.here/"joint_guarded_arc.json").write_text(json.dumps(dict(result=result,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (m.src,m.key,Path(__file__),Path(fit.__file__),Path(fit.j.__file__),Path(m.__file__))})))
