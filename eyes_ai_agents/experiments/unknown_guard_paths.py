"""Unknown read layout plus all per-card trajectories with independent unobserved switches."""
import hashlib
import json
import random
from pathlib import Path
from multiprocessing import Pool
from pysat.solvers import Solver
from unknown_guard_arc import make,src,rows,here
from pysat.formula import IDPool

def circuit(panels,h,roots,cls,d):
    n=len(h);pool=IDPool(start_from=1+max(abs(v) for c in cls for v in c))
    yes=pool.id();cls.append([yes])
    cache={}
    def either(a,b):
        if a==b or b==-yes or a==yes:return a
        if a==-yes or b==yes:return b
        if a==-b:return yes
        k=(min(a,b),max(a,b))
        if k not in cache:
            z=cache[k]=pool.id()
            cls.extend(([-a,z],[-b,z],[-z,a,b]))
        return cache[k]
    flags=[pool.id(),pool.id()]
    for endpoint,other,flag in [(0,d,flags[0]),(d,0,flags[1])]:
        cls.extend(([-h[endpoint],flag,-h[(endpoint-1)%n]],[-h[endpoint],-flag,-h[(other-1)%n]]))
    for x in range(n):
        for row in panels:
            occ=[i for i,c in enumerate(row) if c==x]
            if not occ:continue
            v=h.copy()
            for y in reversed(row[:occ[-1]]):
                v=[v[-1],*v[:-1]]
                a,b=v[0],v[d]
                if x==y:
                    for i,p,q,flag in ((0,a,b,flags[0]),(d,b,a,flags[1])):
                        v[i]=either(-either(-p,flag),-either(-q,-flag))
                    v=[-either(-r,-s) for r,s in zip(v,h)]
                else:v[0]=v[d]=either(a,b)
            cls.extend([-p,s] for p,s in zip(roots[x],v))
    return flags

def forward(panels,heads,locations,d,flags,n=83):
    for x,root in enumerate(locations):
        for row in panels:
            slots={root}
            for c in row:
                if x==c:slots &=heads
                if not slots:return False
                nxt=set()
                for s in slots:
                    other=d if s==0 else 0 if s==d else s
                    special=flags[0] if s==0 else flags[1]
                    if x!=c or other==s or not special:nxt.add((s-1)%n)
                    if x!=c or other==s or special:nxt.add((other-1)%n)
                slots=nxt
    return True

def test(start):
    d=2;panels=[r[start:] for r in rows.values()]
    cls,h,root=make(start,d)
    flags=circuit(panels,h,root,cls,d)
    with Solver(name="cadical195",bootstrap_with=cls) as s:
        s.conf_budget(180000)
        ok=s.solve_limited()
        res=dict(start=start,status=ok,stats=s.accum_stats(),clauses=len(cls))
        if ok:
            model=set(s.get_model())
            heads={i for i,p in enumerate(h) if p in model}
            loc=[next(i for i,v in enumerate(r) if v in model) for r in root]
            fs=[p in model for p in flags]
            assert forward(panels,heads,loc,d,fs)
            res.update(heads=sorted(heads),locations=loc,flags=fs)
        print(start,ok,res["stats"],flush=True)
        return res

def calibrate():
    rng=random.Random(1467);passed=0;failed=0
    for _ in range(50):
        n=9;d=2;heads={0,3,5,7};fs=[False,False]
        loc=rng.sample(range(n),n);deck=sorted(range(n),key=loc.__getitem__)
        panels=[]
        for j in range(3):
            state=deck.copy();row=[]
            for t in range(13):
                k=rng.choice(sorted(heads));row.append(state[k])
                if k in (3,7):state[0],state[d]=state[d],state[0]
                state=state[1:]+state[:1]
            panels.append(row)
        if _%2:loc=rng.sample(range(n),n)
        pool=IDPool();h=[pool.id() for i in range(n)]
        root=[[pool.id() for s in range(n)] for x in range(n)]
        cls=[[val if i in heads else -val] for i,val in enumerate(h)]
        cls += [[val if loc[x]==i else -val] for x,r in enumerate(root) for i,val in enumerate(r)]
        f=circuit(panels,h,root,cls,d)
        with Solver(name="glucose42",bootstrap_with=cls) as s:ok=s.solve(assumptions=[-p for p in f])
        assert ok==forward(panels,heads,loc,d,fs,n)
        passed+=ok;failed+=not ok
    return [passed,failed]
if __name__=="__main__":
    controls=calibrate();print("controls",controls,flush=True)
    with Pool(2) as p:result=p.map(test,(0,1))
    (here/"unknown_guard_paths.json").write_text(json.dumps(dict(results=result,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),here/"unknown_guard_arc.py")}),indent=2))
