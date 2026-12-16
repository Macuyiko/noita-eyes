from four_card_loop import *
from itertools import accumulate
F=Path(__file__)
def parts(n,k,lo=1):
    if k==1:
        if n>=lo:yield (n,)
    else:
        for i in range(lo,n//k+1):
            for tail in parts(n-i,k-1,i):yield (i,)+tail
def anyroute(w,ts):
    n=sum(w);end=[i-1 for i in accumulate(w)];start=[0]+[i+1 for i in end[:-1]]
    z=[1<<i for i in range(n)]
    for t,u in ts:
        for steps,source,dest,forward in [(t,end,start,True),(u,start,end,False)]:
            for _ in range(steps):
                bits=0
                for i in source:bits|=z[i]
                z=[0]+z[:-1] if forward else z[1:]+[0]
                for i in dest:z[i]=bits
    return sum((x>>i)&1 for i,x in enumerate(z))
if __name__=='__main__':
    rng=random.Random(2168)
    for k in (2,3,4):
        for _ in range(12):
            w=rng.choice(list(parts(9,k)))
            a,b=rng.sample(list(itertools.permutations(range(k))),2)
            ts=[(rng.randrange(10),rng.randrange(10)) for _ in range(4)]
            assert anyroute(w,ts)>=oracle((a,b,w),ts)
            if k==2:assert anyroute(w,ts)==oracle((a,b,w),ts)
    out=dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (C,F,P,F.with_name('fresh_clock.py'))},edges=E,coordinates='raw zero-based header inclusive. Jobs early raw0/1 then late raw0/1',seed=2168,results=[])
    for k in (3,4):
        pool=list(parts(83,k))
        live=pool
        for j,start in [(0,1),(0,0),(-1,1),(-1,0)]:
            ts=[(e[j][0][1]-start,e[j][1][1]-start) for e in E]
            # Longer times on both sides of any equality only enlarge reach.
            if j==-1 and start==1:live=early1
            dead=[w for w in live if anyroute(w,ts)==0]
            print(k,j,start,len(pool),len(dead),dead[:3],flush=True)
            out['results'].append(dict(k=k,copy=j,start=start,total=len(pool),dead=dead))
            if j==0 and start==1:early1=dead
            live=dead
    F.with_suffix('.json').write_text(json.dumps(out)+'\n')
