import hashlib,json,sys
from multiprocessing import Pool
from pathlib import Path
from pysat.solvers import Solver
from pysat.formula import IDPool
from unknown_guard_arc import make,src,rows,here

def solve(start,depth,budget):
    n=83;d=2
    panels=[r[start:] for r in rows.values()]
    cls,h,root=make(start,d);pool=IDPool(start_from=1+max(abs(v) for c in cls for v in c))
    yes=pool.id();cls.append([yes])
    flags=[pool.id() for i in h]
    for i,other in [(0,d),(d,0)]:
        cls.extend(([-h[i],flags[i],-h[(i-1)%n]],[-h[i],-flags[i],-h[(other-1)%n]]))
    cache={}
    def either(a,b):
        if a==b or b==-yes or a==yes:return a
        if a==-yes or b==yes:return b
        if a==-b:return yes
        k=(min(a,b),max(a,b))
        if k not in cache:
            z=cache[k]=pool.id();cls.extend(([-a,z],[-b,z],[-z,a,b]))
        return cache[k]
    def gate(g,b,a):
        if a==b:return a
        return either(-either(g,-a),-either(-g,-b))
    for row in panels:
        gates=[pool.id() for t in range(min(depth,len(row)))]
        # Allowed read slots at each shared decision, including the last read.
        read=[]
        for g in gates:
            read.append([-either(-p,-gate(g,q,-q)) for p,q in zip(h,flags)])
        for x in set(row):
            last=max(i for i,c in enumerate(row) if c==x)
            v=(read[last] if last<len(gates) else h).copy()
            for t in range(last-1,-1,-1):
                v=[v[-1],*v[:-1]]
                a,b=v[0],v[d];hit=row[t]==x
                if t<len(gates):
                    v[0]=gate(gates[t],b,a);v[d]=gate(gates[t],a,b)
                elif hit:
                    v[0]=gate(flags[0],b,a);v[d]=gate(flags[d],a,b)
                else:v[0]=v[d]=either(a,b)
                if hit:v=[-either(-p,-q) for p,q in zip(v,read[t] if t<len(gates) else h)]
            cls.extend([-p,s] for p,s in zip(root[x],v))
    with Solver(name="cadical195",bootstrap_with=cls) as solver:
        solver.conf_budget(budget)
        ok=solver.solve_limited()
        res=dict(start=start,depth=depth,status=ok,budget=budget,stats=solver.accum_stats(),clauses=len(cls))
        if ok:
            model=set(solver.get_model());heads={i for i,v in enumerate(h) if v in model};tr={i for i,v in enumerate(flags) if v in model}
            loc=[next(i for i,v in enumerate(r) if v in model) for r in root]
            deck=sorted(range(83),key=loc.__getitem__)
            fits=[]
            for row in panels:
                cur=deck.copy();length=0
                for c in row:
                    s=cur.index(c)
                    if s not in heads:break
                    length+=1
                    if s in tr:cur[0],cur[d]=cur[d],cur[0]
                    cur=cur[1:]+cur[:1]
                fits.append(length)
            assert all(k>=min(depth,len(r)) for k,r in zip(fits,panels))
            assert all(((d-i if i in (0,d) and i in tr else i)-1)%83 not in heads for i in heads)
            res.update(heads=sorted(heads),trigger=sorted(tr),deck=deck,fits=fits)
        return res
def job(args):
    record=solve(*args)
    print(args[:2],record["status"],record.get("fits"),flush=True)
    (here/f"guard_path_back_{args[0]}_{args[1]}.json").write_text(json.dumps(dict(result=record,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),here/"unknown_guard_arc.py")})))
if __name__=="__main__":
    with Pool(4) as p:p.map(job,[(s,d,30000) for d in map(int,sys.argv[1:]) for s in (0,1)])
