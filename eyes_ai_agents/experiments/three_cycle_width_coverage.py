"""Count 37-position layouts with and without a saturated extension, in fixed coordinates."""
from functools import lru_cache
import hashlib
import itertools
import json
from math import comb
from pathlib import Path
from three_cycle_saturated import ROOT,geometries,masks,expand

@lru_cache(None)
def path_counts(n,start,end):
    if n==1:return {start:1} if start==end else {}
    if n==2 and start and end:return {}
    free=max(0,n-2-start-end)
    return {start+end+t:comb(free+1-t,t) for t in range((free+1)//2+1)}

def sizes(p,q,w,k):
    total=0
    for st in itertools.product((0,1),repeat=3):
        for en in itertools.product((0,1),repeat=3):
            if any(en[i] and st[p[i]] and st[q[i]] for i in range(3)):continue
            u,v,z=[path_counts(n,x,y) for n,x,y in zip(w,st,en)]
            total+=sum(a*b*z.get(k-i-j,0) for i,a in u.items() for j,b in v.items())
    a,b=expand(p,q,w)
    maximal=list(masks(a,b,w));covered=0
    for count in range(1,len(maximal)+1):
        for sub in itertools.combinations(maximal,count):
            common=sub[0]
            for h in sub[1:]:common&=h
            covered+=(-1)**(count-1)*comb(common.bit_count(),k)
    return total,covered

def main():
    for n in (5,7,9):
        for p,q,w in geometries(n):
            a,b=expand(p,q,w)
            candidates=list(masks(a,b,w))
            for k in (n//2-1,n//2,n//2+1):
                legal=[sum(1<<j for j in g) for g in itertools.combinations(range(n),k) if all(a[x] not in g or b[x] not in g for x in g)]
                assert sizes(p,q,w,k)==(len(legal),sum(any(x&H==x for H in candidates) for x in legal))
    total=covered=0
    for p,q,w in geometries(83):
        n,c=sizes(p,q,w,37);total+=n;covered+=c
    print(total,covered,covered/total)
    path=Path(__file__);source=ROOT/'data/corpus.json'
    path.with_suffix('.json').write_text(json.dumps(dict(width=37,total=total,covered=covered,convention='Each canonical geometry counted once, read sets in its fixed slot coordinates; stabilizer-related read sets not divided out. Not a prior distribution.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,path.with_name('three_cycle_saturated.py'))})))
if __name__=='__main__':main()
