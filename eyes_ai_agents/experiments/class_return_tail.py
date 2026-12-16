"""Exact finite-state lower tail (floating-point) for one constructed key."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import numpy as np
from class_return_capacity import ROOT, build


def events(rows,cls):
    return np.array([[rows[cls[y]][rows[cls[x]][x]] for y in range(len(cls))] for x in range(len(cls))])


def distribution(triggers,lengths,cap):
    k=len(triggers)
    # For fixed (x,y) at most one next symbol z produces a return. First add
    # every z without increment, then move exactly those transitions up one.
    x,y=np.where(triggers<k)
    destinations=y*k+triggers[x,y]
    current=np.zeros((cap+1,k,k))
    current[0]=1/k**2
    by_length={}
    for length in range(2,max(lengths)+1):
        if length in lengths:
            by_length[length]=current.sum(axis=(1,2))
        if length==max(lengths):
            break
        nxt=np.repeat(current.sum(axis=1)[:,:,None]/k,k,axis=2)
        for count in range(cap+1):
            adjust=np.bincount(destinations,weights=current[count,x,y]/k,minlength=k*k).reshape(k,k)
            nxt[count]-=adjust
            if count<cap:
                nxt[count+1]+=adjust
        current=nxt
    overall=np.array([1.])
    for n in lengths:
        overall=np.convolve(overall,by_length[n])[:cap+1]
    return overall


if __name__=='__main__':
    small=events(*build(5,(2,1)))
    dist=distribution(small,[7],5)
    brute=np.zeros(6)
    for word in itertools.product(range(3),repeat=7):
        brute[sum(small[a,b]==c for a,b,c in zip(word,word[1:],word[2:]))]+=1
    assert np.allclose(dist,brute/(3**7))
    path=ROOT/'data/corpus.json'
    lengths=[len(v)-1 for v in json.loads(path.read_text())['full'].values()]
    table=events(*build(83,(20,20,20)))
    dist=distribution(table,lengths,5)
    rng=random.Random(1374)
    for trial in range(1000):
        cycle=rng.sample(range(60),60)
        if all(table[cycle[i-2],cycle[i-1]]!=cycle[i] for i in range(60)):
            break
    else:
        raise AssertionError('no balanced cycle')
    result=dict(iid_probability_at_most_five=float(dist.sum()),iid_probabilities=dist.tolist(),
                balanced_zero_return_cycle=cycle,trial=trial+1,body_lengths=lengths,
                input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                code_hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [Path(__file__),Path(__file__).with_name('class_return_capacity.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
    print(result['iid_probability_at_most_five'],trial+1)
