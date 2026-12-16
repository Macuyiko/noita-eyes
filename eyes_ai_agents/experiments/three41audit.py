from three41sat import *
from three41 import run,geometries,sizes
from three_cycle_fixed_classes import trial
from itertools import combinations
from math import comb
from functools import lru_cache
Q=Path(__file__)
@lru_cache(None)
def path(n,k):
    if k==0:return [0]
    if n<2*k-1:return []
    return [x<<1 for x in path(n-1,k)]+[(x<<2)|1 for x in path(n-2,k-1)]
def masks41(g):
    a,b=expand(*g)
    i,j,k=g[2]
    for x in range((i+1)//2+1):
        for y in range((j+1)//2+1):
            z=41-x-y
            if not 0<=z<=(k+1)//2:continue
            for u in path(i,x):
                for v in path(j,y):
                    for w in path(k,z):
                        h=u|(v<<i)|(w<<(i+j))
                        if all(not(h>>t & h>>a[t] & h>>b[t] &1) for t in (i-1,i+j-1,82)):yield h
def main():
    rows=list(json.loads(C.read_bytes())['full'].values())
    old=Q.with_name('three41.json')
    data=json.loads(old.read_bytes())
    order=data['order']
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    rng=random.Random(21231)
    out={}
    for frame in (0,1):
        dates=[[i for r in rows for i,c in enumerate(r) if i>=frame and c==x] for x in range(83)]
        counts=[sum(all((j-i)%n!=1%n for i in v for j in v) for v in dates) for n in range(1,84)]
        assert all(m<n for n,m in enumerate(counts,1))
        out['cycles'+str(frame)]=counts
    gs=list(geometries(83))
    samples=[]
    for idx,co in enumerate(data['cohorts']):
        rs=[r[idx%2:] for r in (rows if idx<2 else ctrl)]
        buf=pack(rs)
        for g in rng.sample(gs,20):
            masks=list(masks41(g))
            assert len(masks)==sizes(*g,41)[0]
            H=rng.choice(masks)
            yes=match(rs,0,*g,H)==83
            assert bool(run(g,buf,H)[0][2])==yes
            samples.append((idx,g,H,yes))
        for p,q,w,H in rng.sample(co['live'],min(4,len(co['live']))):
            g=tuple(map(tuple,(p,q,w)))
            assert match(rs,0,*g,H)==83
            assert run(g,buf,H)[0][2]==1
            v=trial(rs,(*g,H),6000)
            samples.append([idx,g,H,v['status']])
    out.update(samples=samples,seed=21231,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [Q,C,old,P,Q.with_name('three_cycle_fixed_classes.py'),Q.with_name('three_cycle_card_matching.py')]},coordinates=data['coordinates'])
    print(Counter(str(s[-1]) for s in samples))
    Q.with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()

