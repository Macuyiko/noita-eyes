"""Enumerate all guarded near-half alphabets, including imperfect alternation."""
import itertools
import json
import hashlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from guarded_wheel import ROOT,domain,guarded,match,observations


def layouts(n,d):
    k=n//2
    # No consecutive heads: one cyclic gap of length three, all others two.
    for origin in range(n):
        yield {(origin+2*i)%n for i in range(k)}
    # Exactly one consecutive pair, whose upper endpoint is a swap slot.
    # Its gap has length one. The other k-1 gaps require two excess units.
    for upper in (0,d):
        for i,j in itertools.combinations_with_replacement(range(k-1),2):
            h={upper}
            x=upper
            for g in range(k-1):
                x=(x+2+(g==i)+(g==j))%n
                h.add(x)
            if guarded(h,d,n):
                yield h


def scan(job):
    d,rows=job
    obs=observations(rows,83)
    order=sorted(range(83),key=lambda c:-sum(map(len,obs[c])))
    data=[sorted((ts for ts in obs[c] if ts),key=len,reverse=True) for c in order]
    counts=Counter()
    for heads in layouts(83,d):
        mask=sum(1<<h for h in heads)
        dom=[]
        for occurrences in data:
            common=(1<<83)-1
            for ts in occurrences:
                common &= domain(ts,mask,d,83)
                if not common:
                    break
            if not common:
                break
            dom.append(common)
        else:
            counts['matching' if not match(dom,83) else 'possible']+=1
            continue
        counts['empty']+=1
    return d,dict(counts)


if __name__=='__main__':
    for n in (5,7,9,11):
        for d in range(1,n):
            generated=list(map(frozenset,layouts(n,d)))
            exact={frozenset(h) for h in itertools.combinations(range(n),n//2) if guarded(set(h),d,n)}
            assert len(generated)==len(exact) and set(generated)==exact
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    reports={}
    with ProcessPoolExecutor(max_workers=8) as pool:
        for start in (0,1):
            sliced=[row[start:] for row in rows.values()]
            reports[start]=dict(pool.map(scan,[(d,sliced) for d in range(1,42)]))
            total=Counter()
            for v in reports[start].values():
                total.update(v)
            print(start,total,flush=True)
    output=dict(reports=reports,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                (path,Path(__file__),Path(__file__).with_name('guarded_wheel.py'))},
                coords='common master deck raw0 or raw1; all 41 endpoint separations up to change of origin')
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
