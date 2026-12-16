from clip_walk import *
from pysat.solvers import Solver
import random
S=Path(__file__)
def unpack(args,x):
    labels,groups,vs,mat=args
    arr=mat@x%83;n=len(labels);ng=len(groups)
    rank={k:int(i) for k,i in zip(labels,arr[:n])}
    assert len(set(rank.values()))==n
    table={}
    forced={}
    for v,val in zip(vs,x):
        for u in ([v] if isinstance(v,tuple) else groups[v]):forced[u]=int(val)
    for G in groups:
        for k,t in G:
            h=(rank[data[k][t]]-rank[data[k][t-1]]+forced[k,t-1])%83-1
            assert 2<=h<=81 and table.setdefault(h,forced[k,t])==forced[k,t]
    return rank,table,forced
def make(rows,r,table,forced,partial,common=False):
    base=300
    def tab(i,j):return 3*i+j+1
    formula=[]
    for h in range(82):
        a,b,c=[tab(h,j) for j in range(3)]
        formula.extend([[a,b,c],[-a,-b],[-a,-c],[-b,-c]])
        if h<2:formula.append([-c])
        if h in table:formula.append([tab(h,table[h])])
    state={}
    for k,row in rows.items():
        end=max([i for a,i in forced if k==a],default=0)
        if not end:continue
        for t in range(end+1):
            base+=3;state[k,t]=base
            if (k,t) in forced:formula.append([base+forced[k,t]])
            if t==0:
                if not common:formula.append([base,base+1,base+2])
                continue
            x,y=row[t-1:t+1]
            if x not in r or y not in r:
                assert partial
                formula.append([base,base+1,base+2]);continue
            for p in (range(3) if not common or t>1 else (r[x],)):
                v=(r[y]-r[x]+p)%83;h=v-int(v>p)
                prefix=[-(base-3+p)] if not common or t>1 else []
                for j in range(3 if h>=2 else 2):
                    q=j+int(v>p)-int(h>=2)
                    formula.append(prefix+[-tab(h,j)]+([base+q] if 0<=q<3 else []))
            if (k,t) in forced:
                for j in range(3):
                    if j!=forced[k,t]:formula.append([-(base+j)])
    with Solver(name='g4',bootstrap_with=formula) as solver:
        solver.conf_budget(2000)
        ok=solver.solve_limited()
        if not ok:return ok
        chosen=set(solver.get_model())
        return [next(j for j in range(3) if tab(h,j) in chosen) for h in range(82)],{k:next(j for j in range(3) if v+j in chosen) for (k,t),v in state.items() if not t and not common}
def test(r,table,forced,rng,n):
    if not make(data,r,table,forced,True):return -1
    for _ in range(n):
        free=sorted(set(range(83))-r.keys())
        remaining=sorted(set(range(83))-set(r.values()))
        rng.shuffle(remaining)
        full=r|dict(zip(free,remaining))
        if make(data,full,table,forced,False):return 1
    return 0
if __name__=='__main__':
    args=problem(data,es);rng=random.Random(2137)
    t=time.monotonic()
    print(Counter(test(*unpack(args,x),rng,10) for x in np.load(PTH.with_suffix('.npy'))),time.monotonic()-t)
