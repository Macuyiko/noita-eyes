"""Minimum contiguous read width in the optional-swap wheel, independent-card relaxation."""
import hashlib
import json
from pathlib import Path
import random
from guarded_wheel import ROOT, match, observations


def domain(times,mask,d,n):
    full=(1<<n)-1
    ends=1|(1<<d)
    live=full
    for t in range(max(times),-1,-1):
        live=((live<<1)&full)|(live>>(n-1))
        if live&ends:
            live|=ends
        if t in times:
            live&=mask
        if not live:
            break
    return live


def width_scan(rows,n,d,stride=1):
    obs=observations(rows,n)
    order=sorted(range(n),key=lambda c:-sum(map(len,obs[c])))
    def feasible(width,start):
        mask=sum(1<<((start+stride*i)%n) for i in range(width))
        domains=[(1<<n)-1]*n
        for c in order:
            for times in obs[c]:
                if times:
                    domains[c]&=domain(times,mask,d,n)
                if not domains[c]:
                    return False
        return match(domains,n)
    def first(width):
        return next((i for i in range(n) if feasible(width,i)),None)
    lo,hi=0,n
    while hi-lo>1:
        mid=(hi+lo)//2
        if first(mid) is None:
            lo=mid
        else:
            hi=mid
    return hi,[i for i in range(n) if feasible(hi,i)]


def checks():
    rng=random.Random(1386)
    for _ in range(60):
        n=9
        d=rng.randrange(1,n)
        heads=set(rng.sample(range(n),rng.randint(1,n)))
        times={rng.randrange(11) for _ in range(4)}
        expected=set()
        for x in range(n):
            live={x}
            for t in range(max(times)+1):
                if t in times:
                    live&=heads
                live={(y-1)%n for v in live for y in ((0,d) if v in (0,d) else (v,))}
            if live:
                expected.add(x)
        assert domain(times,sum(1<<x for x in heads),d,n)==sum(1<<x for x in expected)
    for _ in range(8):
        n=11
        d=rng.randrange(1,n)
        start=rng.randrange(n)
        width=rng.randint(2,7)
        heads=[(start+i)%n for i in range(width)]
        special=set(rng.sample(heads,width//2))
        key=rng.sample(range(n),n)
        rows=[]
        for _ in range(4):
            deck=key.copy()
            row=[]
            for _ in range(30):
                h=rng.choice(heads)
                row.append(deck[h])
                if h in special:
                    deck[0],deck[d]=deck[d],deck[0]
                deck=deck[1:]+deck[:1]
            rows.append(row)
        assert width_scan(rows,n,d)[0]<=width


if __name__=='__main__':
    checks()
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_text())['full']
    results={}
    for start in (0,1):
        result=width_scan([r[start:] for r in rows.values()],83,2)
        results[start]=result
        print(start,result,flush=True)
    files=[corpus,Path(__file__),Path(__file__).with_name('guarded_wheel.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='raw zero-based header-inclusive, shared initial deck at raw0 or raw1; all panels to end',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
