"""Single-card likelihood agreement across different literal opening families."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from naugam_label_discrimination import replace_labels
from naugam_root_neighbors import ROOT,control,sha


def posterior(row,d,s,k):
    # Rows are eye labels; columns are candidate root slots. Future likelihood
    # starts at one, then each event sums over uniformly chosen read heads.
    pos=np.arange(83)
    readable=pos<k
    partner=(pos-d)%83<k
    normal=k-readable.astype(int)-partner.astype(int)
    future=np.ones((83,83))
    for c in reversed(row):
        hit=future[c,(pos+s+d)%83]*readable/k
        future=(future[:,(pos+s)%83]*normal+future[:,(pos+s-d)%83]*partner)/k
        future[c]=hit
    total=future.sum(axis=1)
    if np.any(total==0):raise ValueError('impossible private trajectory')
    return future/total[:,None]


def score(matrices):
    values=[]
    # Only cross the observed 3-panel and 6-panel families. This avoids
    # multiplying the literal long opening shared within either family.
    for a,b in itertools.product(matrices[:3],matrices[3:]):
        weights=83*(a*b).sum(axis=1)
        if np.any(weights<=0):return None
        values.append(float(np.log(weights).sum()))
    return sum(values)/len(values)


def relabeled(base,changed,mats):
    new=[]
    for a,b,m in zip(base,changed,mats):
        inverse=dict(zip(b,a))
        # Unseen label rows are identical (the same all-misses observation).
        new.append(m[[inverse.get(c,c) for c in range(83)]])
    return new


def physical(rows,d,s,k,seed,aligned):
    import random
    rng=random.Random(seed)
    root=rng.sample(range(83),83)
    children={};used={};out=[]
    for row in rows:
        deck=root.copy();values=[];prefix=()
        for t,c in enumerate(row):
            if aligned:prefix=(t,)
            child=prefix+(c,)
            if child not in children:
                choices=set(range(k))-used.setdefault(prefix,set())
                children[child]=rng.choice(sorted(choices))
                used[prefix].add(children[child])
            h=children[child];prefix=child
            values.append(deck[h]);j=(h+d)%83;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        out.append(values)
    return out,root


if __name__=='__main__':
    source=ROOT/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    output={}
    d,s,k=30,11,37
    for name in ['target',*[f'{mode}-{seed}' for mode in ('planted','aligned') for seed in range(1906,1914)]]:
        base,root=(rows,None) if name=='target' else physical(rows,d,s,k,int(name.split('-')[1]),name.startswith('aligned'))
        mats=[posterior(r,d,s,k) for r in base]
        original=score(mats)
        values=[]
        for i in range(24):
            changed,_=replace_labels(base,190700+i)
            permuted=relabeled(base,changed,mats)
            if i==0:assert np.allclose(permuted[0],posterior(changed[0],d,s,k))
            values.append(score(permuted))
        output[name]=dict(plant_key_sha256=hashlib.sha256(bytes(root)).hexdigest() if root else None,input_sha256=hashlib.sha256(json.dumps(base).encode()).hexdigest(),observed=original,controls=values,at_least=sum(x is not None and x>=original for x in values) if original is not None else None)
        print(name,original,min(x for x in values if x is not None),max(x for x in values if x is not None),output[name]['at_least'])
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(output=output,D=d,S=s,K=k,coordinates='raw0, shared vs private initial slots; 18 between-family pairs averaged, no independent-sample interpretation',hashes={p.name:sha(p) for p in (source,path,Path(__file__).with_name('naugam_label_discrimination.py'))})))
