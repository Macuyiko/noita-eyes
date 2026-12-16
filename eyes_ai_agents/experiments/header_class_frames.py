"""Header-class relative frames under synchronized post-header class tapes."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

import numpy as np
from scipy.optimize import linear_sum_assignment


def optimize(traces, header, n):
    # A card from a class-1 panel is normalized by P, a class-0 card by identity.
    matrix=np.zeros((n,n),dtype=int)
    fixed={};same=0
    for a,b,x,y,hard in traces:
        ac,bc=header[a],header[b]
        if ac==bc:
            if hard and x!=y:return None
            same+=int(x==y and not hard)
        else:
            i,j=(x,y) if ac else (y,x)
            if hard:
                if i in fixed and fixed[i]!=j:return None
                fixed[i]=j
            else:matrix[i,j]+=1
    if len(set(fixed.values()))!=len(fixed):return None
    free_i=sorted(set(range(n))-fixed.keys());free_j=sorted(set(range(n))-set(fixed.values()))
    i,j=linear_sum_assignment(matrix[np.ix_(free_i,free_j)],maximize=True)
    perm={**fixed,**{free_i[x]:free_j[y] for x,y in zip(i,j)}}
    score=same+sum(int(matrix[x,y]) for x,y in perm.items())
    errors=[k for k,(a,b,x,y,hard) in enumerate(traces) if (perm[x] if header[a] else x)!=(perm[y] if header[b] else y)]
    assert not any(traces[k][-1] for k in errors)
    assert score+len(errors)==sum(not r[-1] for r in traces)
    return dict(loss=len(errors),errors=errors,perm=[perm[k] for k in range(n)])


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rng=random.Random(1633)
    for _ in range(80):
        n=5
        tr=[(0,1,rng.randrange(n),rng.randrange(n),k%7==0) for k in range(19)]
        header=[rng.randrange(2),rng.randrange(2)]
        got=optimize(tr,header,n)
        best=None
        for p in itertools.permutations(range(n)):
            bad=[h for a,b,x,y,h in tr if (p[x] if header[a] else x)!=(p[y] if header[b] else y)]
            if not any(bad):best=len(bad) if best is None else min(best,len(bad))
        assert (got['loss'] if got else None)==best
    names=['E1','W1','E2','E4','E5','W4']
    pairs=[(0,1,50),(3,4,43)]
    trace=[(a,b,rows[names[a]][t],rows[names[b]][t],False) for a,b,end in pairs for t in range(1,end)]
    results={}
    for strict in (False,True):
        hard=[]
        if strict:
            for trio,end in [((0,1,2),25),((3,4,5),21)]:
                for a,b in itertools.combinations(trio,2):
                    hard.extend((a,b,rows[names[a]][t],rows[names[b]][t],True) for t in range(1,end))
        fits=[]
        for tail in itertools.product(range(2),repeat=5):
            header=(0,*tail)
            r=optimize(trace+hard,header,83)
            if r:fits.append(dict(header=header,**r))
        minimum=min(x['loss'] for x in fits)
        results[str(strict)]=dict(best=minimum,histogram=dict(Counter(x['loss'] for x in fits)),best_fits=[x for x in fits if x['loss']==minimum])
        forced=[]
        for k,r in enumerate(trace):
            if all(k in f['errors'] for f in results[str(strict)]['best_fits']):
                a,b,x,y,_=r
                if all((trial:=optimize(trace+hard+[(a,b,x,y,True)],f['header'],83)) is None or trial['loss']>minimum for f in results[str(strict)]['best_fits']):
                    forced.append([names[a],names[b],k+1 if k<49 else k-48])
        results[str(strict)]['unavoidable_at_minimum']=forced
        print('forced',forced)
        print(strict,minimum,results[str(strict)]['histogram'],flush=True)
    # Independent frames can always be realized at the relative-map level by
    # sharing one base class between pairs and choosing a separate other class.
    independent=[]
    for a,b,end in pairs:
        subset=[x for x in trace if x[0]==a]
        r=optimize(subset,{a:0,b:1},83)
        independent.append(r['loss'])
    strict_independent=[]
    for a,b,end in pairs:
        subset=[x for x in trace if x[0]==a]
        long_prefix=24 if a==0 else 20
        hard=[(*r[:4],True) for r in subset[:long_prefix]]
        strict_independent.append(optimize(subset+hard,{a:0,b:1},83)['loss'])
    print('independent',independent,strict_independent)
    key=list(range(83));rng.shuffle(key);inv=np.argsort(key).tolist()
    plant=[(a,b,x,(key[x] if a==0 else inv[x]),False) for a,b,_ in pairs for x in rng.sample(range(83),30)]
    assert optimize(plant,[1,0,0,0,1,0],83)['loss']==0
    here.joinpath('header_class_frames.json').write_text(json.dumps(dict(results=results,independent=independent,strict_independent=strict_independent,names=names,plant_sha256=hashlib.sha256(bytes(key)).hexdigest(),
        coordinates='E1/W1 raw[1:50); E4/E5 raw[1:43); optional equal-input triple raw[1:25),[1:21); retrospective',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (corpus,Path(__file__))})))

if __name__=='__main__':main()

