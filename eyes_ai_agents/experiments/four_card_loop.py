from fresh_clock import C,ties
from three_cycle_saturated import geometries,expand
from pathlib import Path
import random,json,hashlib,itertools
from collections import Counter
P=Path(__file__)
D=json.loads(C.read_bytes())['full']
cycle=[40,21,26,67,40]
E=[]
for x,y in zip(cycle,cycle[1:]):
    choices=[]
    for u,v,_,b in ties(D):
        if not b:continue
        if D[u[0]][u[1]]==y:u,v=v,u
        if (D[u[0]][u[1]],D[v[0]][v[1]])==(x,y):choices.append((u,v))
    E.append(sorted(choices))
assert list(map(len,E))==[2,3,2,2]
def plan(g,reverse):
    a,b,w=g
    starts=[0,w[0],w[0]+w[1]]
    ends=[i-1 for i in starts[1:]+[sum(w)]]
    if reverse:return [(ends[i],starts[a[i]],starts[b[i]]) for i in range(3)]
    return [(starts[i],ends[a.index(i)],ends[b.index(i)]) for i in range(3)]
def loop(g,ts):
    n=sum(g[2]);z=[1<<i for i in range(n)]
    f=plan(g,False);r=plan(g,True)
    for t,u in ts:
        for _ in range(t):
            y=[0]+z[:-1]
            for j,h,k in f:y[j]=z[h]|z[k]
            z=y
        for _ in range(u):
            y=z[1:]+[0]
            for j,h,k in r:y[j]=z[h]|z[k]
            z=y
        if all(x==(1<<n)-1 for x in z):return n
    return sum((x>>i)&1 for i,x in enumerate(z))
def oracle(g,ts):
    a,b=expand(*g);n=len(a)
    def walk(i,t):
        v={i}
        for _ in range(t):v={m[x] for m in (a,b) for x in v}
        return v
    def closed(i):
        s={i}
        for t,u in ts:
            H=set.union(*(walk(j,t) for j in s)) if s else set()
            s={j for j in range(n) if walk(j,u)&H}
        return i in s
    return sum(closed(i) for i in range(n))
if __name__=='__main__':
    rng=random.Random(2167)
    for n in (5,7,9):
        pool=list(geometries(n))
        for _ in range(40):
            g=rng.choice(pool);ts=[(rng.randrange(10),rng.randrange(10)) for _ in range(4)]
            assert loop(g,ts)==oracle(g,ts)
    gs=list(geometries(83))
    assert len(gs)==3362
    out=dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (C,P,P.with_name('fresh_clock.py'),P.with_name('three_cycle_saturated.py'),P.with_name('seeded_row_pair_classes.py'))},edges=E,coordinates='raw zero-based header inclusive. Jobs early raw0/1 then late raw0/1',seed=2167,gs=gs,counts=[])
    for j in [0,-1]:
        for start in [0,1]:
            ts=[(e[j][0][1]-start,e[j][1][1]-start) for e in E]
            assert sum(t-u for t,u in ts)==-19
            res=[loop(g,ts) for g in gs]
            print(j,start,ts,Counter(a for a,r in zip([g[:2] for g in gs],res) if not r),sum(x==0 for x in res),flush=True)
            out['counts'].append(res)
    P.with_suffix('.json').write_text(json.dumps(out)+'\n')
