"""Three-cycle binary rows on 83 cards, saturated guard and root reachability."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

from seeded_row_pair_classes import ROOT,classes,expand,pair,rename


def geometries(n):
    for case in classes(n,(3,)):
        a,b=case['rows']
        sym=[g for g in itertools.permutations(range(3)) if pair(rename(a,g),rename(b,g))==(a,b)]
        for i in range(1,n-1):
            for j in range(1,n-i):
                w=(i,j,n-i-j)
                if all(w<=tuple(w[h] for h in g) for g in sym):yield a,b,w


def masks(a,b,w):
    n=len(a)
    for phases in itertools.product(range(2),repeat=3):
        H=0;offset=0
        for phase,length in zip(phases,w):
            H|=sum(1<<j for j in range(offset+phase,offset+length,2))
            offset+=length
        if H.bit_count()!=(n+1)//2:continue
        if all(not ((H>>h)&(H>>a[h])&(H>>b[h])&1) for h in range(n)):yield H


def filter_root(rows,frame,a,b,w,H,detail=False):
    # Possible positions from which a card can reach a readable position at
    # each date. A passive card can take either move, even at a read head.
    n=len(a);allbits=(1<<n)-1
    ends=list(itertools.accumulate(w))
    edge=sum(1<<(e-1) for e in ends)
    linear=allbits^edge
    sources=[]
    for e in ends:
        x=e-1
        dest=sum(1<<v for v in {a[x],b[x]})
        sources.append((1<<x,dest))
    allowed=[allbits]*n
    reach=H
    for t in range(max(map(len,rows))-frame):
        for row in rows:
            if frame+t<len(row):
                c=row[frame+t];allowed[c]&=reach
                if not allowed[c]:return False,t+1
        reach=(reach>>1)&linear | sum(bit for bit,dest in sources if reach&dest)
    # Exact bipartite matching for remaining one-observation domains.
    owner={}
    def augment(c,seen):
        bits=allowed[c]
        while bits:
            bit=bits&-bits;bits-=bit
            if bit in seen:continue
            seen.add(bit)
            if bit not in owner or augment(owner[bit],seen):
                owner[bit]=c;return True
        return False
    return all(augment(c,set()) for c in sorted(range(n),key=lambda c:allowed[c].bit_count())),0


def main():
    source=ROOT/'data/corpus.json';rows=list(json.loads(source.read_text())['full'].values())
    rng=random.Random(1919)
    # Preserve within-panel words and aligned panel structure inside 16-cell blocks.
    order=rng.sample(range(6),6)
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    cohorts=[(rows,0),(rows,1),(ctrl,0),(ctrl,1)]
    survivors=[[] for _ in cohorts];fail=[Counter() for _ in cohorts]
    ngeom=layouts=guarded=0
    plants=[]
    for p,q,w in geometries(83):
        ngeom+=1;a,b=expand(p,q,w)
        layouts_here=list(masks(a,b,w))
        guarded+=bool(layouts_here)
        for H in layouts_here:
            layouts+=1
            if len(plants)<24 and (not plants or rng.randrange(100)==0):
                deck=rng.sample(range(83),83)
                heads=[h for h in range(83) if H>>h&1]
                flag={h:rng.choice([m for m in (a,b) if not H>>m[h]&1]) for h in heads}
                sample=[]
                for row in rows:
                    d=deck[:];r=[]
                    for _ in row:
                        h=rng.choice(heads);r.append(d[h]);nxt=d[:]
                        for x,y in enumerate(flag[h]):nxt[y]=d[x]
                        d=nxt
                    sample.append(r)
                assert filter_root(sample,0,a,b,w,H)[0]
                plants.append(hashlib.sha256(bytes(deck+heads+[int(flag[h]==a) for h in heads]+list(a)+list(b))).hexdigest())
            for z,(data,frame) in enumerate(cohorts):
                ok,t=filter_root(data,frame,a,b,w,H)
                if ok:survivors[z].append((p,q,w,H))
                else:fail[z][t]+=1
    assert ngeom==3362
    checks=0
    for n in (5,7,9):
        for p,q,w in geometries(n):
            a,b=expand(p,q,w)
            brute={sum(1<<j for j in hs) for hs in itertools.combinations(range(n),(n+1)//2) if all(a[h] not in hs or b[h] not in hs for h in hs)}
            assert brute==set(masks(a,b,w));checks+=1
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(geometries=ngeom,guarded_geometries=guarded,layouts=layouts,survivors=survivors,failures=fail,order=order,plants=plants,small=checks,frame='common raw0 or raw1 reset, unknown root and injective head/class layout. Previously exposed all nine panels. Followed by identical analysis on one shared block reorder.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,path.with_name('seeded_row_pair_classes.py'))})))
    print(ngeom,guarded,layouts,list(map(len,survivors)),[max(f,default=-1) for f in fail],len(plants),checks)
if __name__=='__main__':main()

