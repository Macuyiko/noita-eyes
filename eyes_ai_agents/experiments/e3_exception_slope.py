"""Linear return equations with one exceptional multiplier and free letter offsets."""
import hashlib
import json
import random
from pathlib import Path
import numpy as np
from numba import njit, prange

HERE=Path(__file__).parent
INV=np.array([0]+[pow(i,-1,83) for i in range(1,83)])


@njit
def possible(p,ct,n,a,b,x):
    width=2*n
    labels=np.zeros((83,width),np.int64)
    seen=np.zeros(83,np.bool_)
    basis=np.zeros((width,width),np.int64)
    used=np.zeros(width,np.bool_)
    accum=np.zeros(n,np.int64)
    scale=1
    for t in range(len(p)):
        h=p[t]
        c=ct[t]
        v=np.zeros(width,np.int64)
        v[h]=scale
        v[n:]=accum
        if seen[c]:
            delta=(v-labels[c])%83
            for i in range(width):
                coef=delta[i]
                if coef==0:continue
                if not used[i]:
                    used[i]=True
                    for j in range(i,width):basis[i,j]=delta[j]*INV[coef]%83
                    break
                for j in range(i,width):
                    delta[j]=(delta[j]-coef*basis[i,j])%83
        else:
            labels[c]=v
            seen[c]=True
        scale=scale*INV[b if h==x else a]%83
        accum[h]=(accum[h]-scale)%83
    # Express all unknown heads and offsets in the free coordinates.
    forms=np.eye(width,dtype=np.int64)
    for i in range(width-1,-1,-1):
        if used[i]:
            forms[i,:]=0
            for j in range(i+1,width):
                if basis[i,j]:
                    for k in range(width):
                        forms[i,k]=(forms[i,k]-basis[i,j]*forms[j,k])%83
    for i in range(n):
        for j in range(i):
            if np.all(forms[i]==forms[j]):return False
    roots=np.zeros_like(labels)
    for c in range(83):
        if seen[c]:
            for j in range(width):
                if labels[c,j]:
                    for k in range(width):
                        roots[c,k]=(roots[c,k]+labels[c,j]*forms[j,k])%83
            for d in range(c):
                if seen[d] and np.all(roots[d]==roots[c]):return False
    return True


@njit(parallel=True)
def sweep(p,ct,n,x):
    ans=np.zeros((82,82),np.uint8)
    for i in prange(82):
        for j in range(82):
            ans[i,j]=possible(p,ct,n,i+1,j+1,x)
    return ans


def main():
    src=HERE/'e3_class_distinctions.json'
    corpus=HERE.parent/'data/corpus.json'
    d=json.loads(src.read_bytes())
    chars=d['letters']
    p=np.array([chars.index(c) for c in d['word']])
    n=len(chars)
    ct=np.array(json.loads(corpus.read_bytes())['full']['E3'])
    rng=random.Random(1720)
    hashes=[]
    for x in range(n):
        deck=np.array(rng.sample(range(83),83))
        heads=np.array(rng.sample(range(83),n))
        offs=np.array([rng.randrange(83) for _ in chars])
        a,b=rng.sample(range(1,83),2)
        hashes.append(hashlib.sha256(bytes(deck.tolist()+heads.tolist()+offs.tolist()+[a,b,x])).hexdigest())
        vals=[]
        for h in p:
            vals.append(deck[heads[h]])
            deck[((b if h==x else a)*np.arange(83)+offs[h])%83]=deck.copy()
        vals=np.array(vals)
        assert possible(p,vals,n,a,b,x)
        if x==0:
            planted=sweep(p[:100],vals[:100],n,x)
            assert planted[a-1,b-1]
            remaining=[(int(i+1),int(j+1)) for i,j in np.argwhere(planted)
                       if possible(p,vals,n,i+1,j+1,x)]
            plant=dict(actual=[a,b],prefixCount=int(planted.sum()),full=remaining)
    out={}
    for name,row in [('target',ct),('rotation',np.roll(ct,-68))]:
        out[name]={}
        for x,c in enumerate(chars):
            ans=sweep(p,row,n,x)
            out[name][c]=(np.argwhere(ans)+1).tolist()
        print(name,{c:len(s) for c,s in out[name].items()},flush=True)
    if not any(out['target'].values()):
        # Find when the linear collision test first rejects every assignment.
        lo,hi=0,len(ct)
        last=None
        while hi-lo>1:
            m=(lo+hi)//2
            for x,c in enumerate(chars):
                matches=np.argwhere(sweep(p[:m],ct[:m],n,x))
                if len(matches):
                    lo=m
                    last=[c,*(matches[0]+1).tolist()]
                    break
            else:
                hi=m
        out['boundary']=dict(lastLength=lo,firstRejectedLength=hi,lastCandidate=last,
                             actualCell=int(ct[hi-1]))
    out.update(plant=plant,plantKeyHashes=hashes,coordinates='E3 raw[0,137); literal source[41,178); retrospective',
               hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (src,corpus,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':
    main()
