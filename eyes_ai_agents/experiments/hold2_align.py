from hold2_sched import *
from hold_class import canon,check,plant
from ortools.sat.python import cp_model as cp
from functools import lru_cache
src=Path(__file__)
G={k:[(T[a,i+t],T[b,j+t]) for t in range(n)] for k,(a,i,b,j,n) in windows.items()}
W={k:{t for t in range(n)if ((a,i+t),(b,j+t))in ties} for k,(a,i,b,j,n) in windows.items()}
assert sum(map(len,W.values()))==60
@lru_cache(None)
def valid(e):return bool(check(e))
def ok(v):
    return valid(canon([(u,w,q)for q,(k,l,r)in enumerate(v,1)for u,w in G[k][l:r]]))
def shrink(v):
    v=list(v)
    for i in range(len(v)):
        for end in (0,1):
            while True:
                k,l,r=v[i]
                if r==l:break
                t=v.copy();t[i]=(k,l+1-end,r-end)
                if ok(t):break
                v=t
    return tuple(t for t in v if t[1]<t[2])
def split(ed,start):
    for k,g in G.items():
        l=start
        for r in sorted(ed[k])+[len(g)]:
            if l<r:yield (k,l,r)
            l=r+1
def run(start,weak):
    m=cp.CpModel()
    b={(k,t):m.new_bool_var('')for k,g in G.items()for t in range(start,len(g))}
    for (k,t),v in b.items():
        if weak and t in W[k]:m.add(v==0)
    m.minimize(sum(b.values()))
    s=cp.CpSolver();s.parameters.num_search_workers=6
    cuts=set()
    for iteration in range(500):
        status=s.solve(m);assert status==cp.OPTIMAL
        ed={k:[t for t in range(start,len(G[k])) if s.value(b[k,t])]for k in G}
        seg=list(split(ed,start));new=set()
        for v in [(x,) for x in seg]+list(itertools.combinations(seg,2)):
            if not ok(v):
                for order in [v,v[::-1]]:
                    z=tuple(sorted(shrink(order)));new.add(z)
        if not new:
            return dict(start=start,weak=weak,minimum=int(s.objective_value),ed=ed,cuts=sorted(cuts))
        for z in new:
            assert z not in cuts
            cuts.add(z)
            m.add_bool_or([b[k,t]for k,l,r in z for t in range(l,r)])
    raise ValueError('iteration cap')
if __name__=='__main__':
    tests=[plant(225800+i,n)for i,n in enumerate([1,2,3,5,37]*2)]
    out=[]
    for start in [1,0]:
        for weak in [True,False]:
            r=run(start,weak);out.append(r);print(start,weak,r['minimum'],r['ed'],len(r['cuts']),flush=True)
    stats={}
    for k,l in itertools.combinations(G,2):
        stats[k+'+'+l]=next(i for i in range(1,18)if ok([(t,i,len(G[t])-i)for t in (k,l)]))
    print(stats)
    print({k:ok([(k,1,len(G[k]))]) for k in G})
    paths=[C,src,file]+[src.with_name(x+'.py')for x in ['branch_min','branch_phase','hold_class']]
    src.with_suffix('.json').write_text(json.dumps(dict(results=out,trims=stats,scope='raw zero-based header-inclusive [1,end), exposed. Cuts relative half-open.',windows=windows,controls=tests,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in paths}),indent=2))
