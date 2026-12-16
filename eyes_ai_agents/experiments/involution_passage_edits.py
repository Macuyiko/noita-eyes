"""Odd-offset passages in a deck updated by exactly two self-inverse permutations."""
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
CORES=[('H1','E2',39,'E2',74,24),('H3','E4',68,'W4',71,33),('H5','W1',30,'E2',35,22)]
def profile(a,b):
    # A contradiction at offsets i,j invalidates every all-equal run that
    # spans both. A different plaintext anywhere in [i,j] breaks that run.
    bad=[]
    for i,(x,y) in enumerate(zip(a,b)):
        for j in range(i+1,len(a)):
            u,v=a[j],b[j]
            if ((x==u)!=(y==v)) or ((x==v)!=(y==u)):
                bad.append((i,j))
    # Minimum interval hitting set = maximum disjoint interval packing.
    packing=[]
    for i,j in sorted(bad,key=lambda p:p[1]):
        if not packing or i>packing[-1][1]:packing.append((i,j))
    return bad,packing

def experiment(a,b):
    bad,pack=profile(a,b)
    choices=[v for v in itertools.product(*(range(i,j+1) for i,j in pack))
             if all(any(i<=t<=j for t in v) for i,j in bad)]
    assert choices
    first=min(bad,key=lambda p:(p[1],-p[0])) if bad else None
    short=min(bad,key=lambda p:(p[1]-p[0],p[0])) if bad else None
    return dict(bound=len(pack),packing=pack,shortest=short,first=first,firstPairs=None if first is None else [(a[t],b[t]) for t in first],
                minimum_hitting_sets=len(choices),forced=sorted(set.intersection(*(set(v) for v in choices))),
                conflicts=bad)

def main():
    source=HERE.parent/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    rng=random.Random(1889);plants=[]
    for rep in range(64):
        n=83;root=rng.sample(range(n),n);perms=[]
        for _ in range(2):
            mix=rng.sample(range(n),n);perm=list(range(n))
            for x,y in zip(mix[::2],mix[1::2]):perm[x]=y;perm[y]=x
            perms.append(perm)
        classes=rng.choices(range(2),k=37)
        word=rng.choices(range(37),k=33)
        def panel(prefix):
            d=root[:];out=[]
            for h in prefix+word:
                out.append(d[h]);d=[d[j] for j in perms[classes[h]]]
            return out[-len(word):]
        a=panel(rng.choices(range(37),k=16));b=panel(rng.choices(range(37),k=19))
        assert not profile(a,b)[0]
        plants.append(hashlib.sha256(bytes(root+perms[0]+perms[1]+classes)).hexdigest())
    results={}
    for name,p,i,q,j,n in CORES:
        a=rows[p][i:i+n];b=rows[q][j:j+n]
        assert (j-i)%2 and len(set(zip(a,b)))==len(set(a))==len(set(b))
        item=experiment(a,b);ctrl=[]
        for _ in range(512):
            rename=rng.sample(range(83),83)
            ctrl.append(len(profile(a,[rename[x] for x in b])[1]))
        item['rename_bound_hist']={x:ctrl.count(x) for x in sorted(set(ctrl))}
        results[name]=item
    return dict(results=results,plantkeys=plants,seed=1889,cores=CORES,
        frame='raw header-inclusive zero-based. Relative coordinates in result index into each aligned core. Same entry chart for cross-panel comparisons, same-panel needs no reset assumption. Both rows are fixed position involutions; emit then update.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
