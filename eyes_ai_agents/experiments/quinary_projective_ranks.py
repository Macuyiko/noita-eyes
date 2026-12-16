"""Optimistic inlier ceilings for projective relabelings across eye-rank conventions."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import numpy as np
from frozen_cross_ratios import ROOT,CORES,P,INV,apply

def orders():
    unique={}
    digits=[(x//25,(x//5)%5,x%5) for x in range(P)]
    for axes in itertools.permutations(range(3)):
        for labels in itertools.permutations(range(5)):
            order=sorted(range(P),key=lambda x:tuple(labels[digits[x][a]] for a in axes))
            rank=np.argsort(order)
            # A global reversal conjugates every projective map by an affine map.
            canonical=min(tuple(rank),tuple(P-1-rank))
            unique[canonical]=1
    return np.array(sorted(unique),dtype=int)


def ceilings(chart,rules):
    a,b=map(np.array,zip(*chart))
    i,j,k=np.array(list(itertools.combinations(range(len(a)),3))).T
    lookup=np.array(INV)
    scores=[]
    # Groups of triples identify exactly the same projective map iff they lie
    # among its inliers, so a group of size choose(m,3) certifies m matches.
    counts={math.comb(m,3):m for m in range(3,len(a)+1)}
    for perm in rules:
        x=perm[a];y=perm[b]
        u,v,w=x[i],x[j],x[k];r,s,t=y[i],y[j],y[k]
        m=(v-w)*(s-r)%P;n=(v-u)*(s-t)%P
        aa=(m*t-n*r)%P;bb=(w*n*r-u*m*t)%P
        cc=(m-n)%P;dd=(w*n-u*m)%P
        scale=lookup[np.where(aa!=0,aa,np.where(bb!=0,bb,np.where(cc!=0,cc,dd)))]
        code=(((aa*scale%P)*P+bb*scale%P)*P+cc*scale%P)*P+dd*scale%P
        peak=int(np.unique(code,return_counts=True)[1].max())
        scores.append(counts[peak])
    return np.array(scores)


if __name__=='__main__':
    source=ROOT/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    charts=[]
    for _,p,i,q,j,n in CORES:
        charts.append(list(dict.fromkeys(zip(rows[p][i:i+n],rows[q][j:j+n]))))
    rules=orders();rng=np.random.default_rng(1909)
    def assess(charts,rules):
        scores=np.array([ceilings(p,rules) for p in charts])
        return dict(per_window=scores.max(axis=1).tolist(),best_joint=int(scores.sum(axis=0).max()))
    target=assess(charts,rules)
    inverse=np.argsort(rules[17]);pmap=rules[17]
    planted=[]
    for chart in charts:
        while True:
            m=tuple(map(int,rng.integers(0,P,size=4)))
            if m[2] and (m[0]*m[3]-m[1]*m[2])%P and all(apply(m,pmap[x])<P for x,y in chart):break
        planted.append([(x,int(inverse[apply(m,pmap[x])])) for x,y in chart])
    plant=assess(planted,rules);assert plant['best_joint']==sum(map(len,charts))
    hist=Counter(itertools.chain.from_iterable(rows.values()));controls=[]
    for _ in range(19):
        rename=np.arange(P)
        for f in set(hist.values()):
            g=[v for v in range(P) if hist[v]==f];rename[g]=rng.permutation(g)
        controls.append(assess(charts,rules[:,rename]))
    print(len(rules),list(map(len,charts)),target,plant,[r['best_joint'] for r in controls])
    path=Path(__file__);path.with_suffix('.json').write_text(json.dumps(dict(target=target,control=controls,plant=plant,distinct_ranks_up_to_reversal=len(rules),chart_sizes=list(map(len,charts)),coordinates=CORES,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,Path(__file__).with_name('frozen_cross_ratios.py'))})))
