"""Propagate forced input equalities on candidate end-to-start joins."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import numpy as np
from numba import njit
from scroll_overlap import overlap,order

HERE=Path(__file__).parent


@njit
def root(par,x):
    while par[x]!=x:
        par[x]=par[par[x]]
        x=par[x]
    return x


@njit
def compatible(ct,starts,ends,joins):
    par=np.arange(len(ct))
    for i,j,n in joins:
        for t in range(n):
            par[root(par,ends[i]-n+t)]=root(par,starts[j]+t)
    neq=[]
    for i,s in enumerate(starts):
        for j in range(i):
            z=starts[j]
            for t in range(min(ends[i]-s,ends[j]-z)):
                if ct[s+t]!=ct[z+t]:
                    neq.append((s+t,z+t))
                    break
                par[root(par,s+t)]=root(par,z+t)
    stop=np.empty(len(ct),np.int64)
    for s,e in zip(starts,ends):stop[s:e]=e
    while True:
        ids=np.array([root(par,i) for i in range(len(ct))])
        for a,b in neq:
            if ids[a]==ids[b]:return False
        # All occurrence pairs of a forced input, including within a panel.
        prev=np.full(len(ct),-1)
        heads=np.full(len(ct),-1)
        for i,k in enumerate(ids):
            prev[i]=heads[k]
            heads[k]=i
        changed=False
        for i in range(len(ct)):
            j=prev[i]
            while j>=0:
                # Only maximal runs can propagate additional information.
                if i==0 or j==0 or stop[i-1]!=stop[i] or stop[j-1]!=stop[j] or ids[i-1]!=ids[j-1]:
                    t=0
                    while i+t<stop[i] and j+t<stop[j] and ids[i+t]==ids[j+t]:
                        for k in range(t):
                            if (ct[i+t]==ct[i+k])!=(ct[j+t]==ct[j+k]):return False
                        t+=1
                    if i+t<stop[i] and j+t<stop[j]:
                        # The entry relative deck map still applies at the
                        # next read. A known image identifies the same head.
                        for k in range(t):
                            if ct[i+k]==ct[i+t] and ct[j+k]==ct[j+t]:
                                a,b=root(par,i+t),root(par,j+t)
                                if a!=b:par[a]=b;changed=True
                                break
                j=prev[j]
        if not changed:return True


def flatten(rows):
    ends=np.cumsum(list(map(len,rows)))
    return np.concatenate(rows),np.r_[0,ends[:-1]],ends


def main():
    corpus=HERE.parent/'data/corpus.json'
    full=json.loads(corpus.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    arg=flatten(rows)
    rng=random.Random(1724)
    keys=[]
    for _ in range(24):
        tape=rng.choices(range(13),k=75)
        deck=rng.sample(range(83),83)
        moves=[rng.sample(range(83),83) for _ in range(2)]
        keys.append(hashlib.sha256(bytes(deck+moves[0]+moves[1])).hexdigest())
        plant=[]
        for off in (0,10,20):
            state=deck.copy()
            vals=[]
            for h in tape[off:off+55]:
                vals.append(state[h])
                state=[state[i] for i in moves[h%2]]
            plant.append(vals)
        assert compatible(*flatten(plant),np.array([(0,1,45),(1,2,45)]))
    domains={}
    for i,j in itertools.permutations(range(9),2):
        domains[i,j]=[n for n in range(1,overlap(rows[i],rows[j])[0]+1)
                      if compatible(*arg,np.array([[i,j,n]]))]
    w=[[[[max(domains.get((i,j),[]) or [0])]] for j in range(9)] for i in range(9)]
    out={}
    for ring in (False,True):
        high,ways,_=order(w,ring)
        tried=0;ok=0;first=None
        for p in itertools.permutations(range(9)):
            if ring and p[0]!=0:continue
            joins=[(i,j,w[i][j][0][0]) for i,j in zip(p,p[1:]+(p[:1] if ring else ()))]
            if sum(v for i,j,v in joins)!=high:continue
            tried+=1
            if compatible(*arg,np.array(joins)):
                ok+=1
                if first is None:first=joins
        assert tried==ways
        out['circle' if ring else 'line']=dict(lowerBound=sum(map(len,rows))-high,
                                               optimumTried=tried,passConsistency=ok,example=first)
    data=dict(result=out,domains={str(k):v for k,v in domains.items()},plantKeyHashes=keys,
              scope='raw1 forward body only; common starting deck, fixed distinct heads and input-specific position permutation; free latent alphabet in necessary equality test',
              hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [corpus,Path(__file__),HERE/'scroll_overlap.py']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(data))
    print(out)


if __name__=='__main__':main()
