"""All-corpus two-anchor common-deck necessity test. All heads independently free."""
import ctypes
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import random
import tempfile

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

HERE=Path(__file__).resolve().parent
A,B,N=66,5,83
others=[c for c in range(N) if c not in (A,B)]
native=Path(tempfile.gettempdir())/'naugam_anchor_pairs1429.dll'
lib=ctypes.CDLL(str(native))
ip=np.ctypeslib.ndpointer(dtype=np.int32,ndim=1,flags='C_CONTIGUOUS')
lib.pairs.argtypes=[ip,ip]+[ctypes.c_int]*6+[np.ctypeslib.ndpointer(dtype=np.uint8,ndim=2,flags='C_CONTIGUOUS')]
lib.pairs.restype=None


def relation(rows,d,s,a,b,k=37):
    out=np.empty((N,N),dtype=np.uint8)
    lib.pairs(np.concatenate(rows).astype(np.int32),np.array([len(r) for r in rows],dtype=np.int32),
              len(rows),d,s,k,a,b,out)
    return out


def oracle(row,d,s,a,b):
    x,y=np.indices((N,N))
    future=x!=y
    for c in reversed(row):
        prev=np.zeros_like(future)
        for h in range(37):
            j=(h+d)%N
            u=np.where(x==h,j,np.where(x==j,h,x))
            v=np.where(y==h,j,np.where(y==j,h,y))
            prev|=((x==h)==(c==a))&((y==h)==(c==b))&future[(u+s)%N,(v+s)%N]
        future=prev&(x!=y)
    return future


def screen(rows,d,s,key=None):
    ab=relation(rows,d,s,A,B)
    ra=np.array([relation(rows,d,s,A,c) for c in others])
    rb=np.array([relation(rows,d,s,B,c) for c in others])
    if key is not None:
        i,j=key.index(A),key.index(B)
        assert ab[i,j]
        for n,c in enumerate(others):
            assert ra[n,i,key.index(c)] and rb[n,j,key.index(c)]
    candidates=np.argwhere(ab)
    tested=0
    for i,j in candidates:
        chart=ra[:,i,:]&rb[:,j,:]
        chart[:,[i,j]]=0
        if not chart.any(axis=1).all():continue
        tested+=1
        assignment=maximum_bipartite_matching(csr_matrix(chart),perm_type='column')
        if np.all(assignment>=0):
            return dict(d=d,s=s,anchor_pairs=len(candidates),matching_calls=tested,
                        witness=[int(i),int(j),assignment.tolist()])
    return dict(d=d,s=s,anchor_pairs=len(candidates),matching_calls=tested,witness=None)


def main():
    src=HERE.parent/'data/corpus.json'
    prior=HERE/'naugam_root_cost_scan.json'
    raw=json.loads(src.read_bytes())
    rows=[raw['full'][p] for p in raw['names']]
    assert sum(map(len,rows))==1036
    for d,s in [(1,36),(33,8),(7,31),(40,2)]:
        check=[[A,B,3,A,4,B],[3,A,4,B,3]]
        expected=np.logical_and.reduce([oracle(row,d,s,A,B) for row in check])
        assert np.array_equal(expected,relation(check,d,s,A,B))
    rng=random.Random(1429)
    key=rng.sample(range(N),N)
    plant=[]
    for row in rows:
        deck=key.copy()
        ct=[]
        for _ in row:
            h=rng.randrange(37)
            ct.append(deck[h])
            j=(h+30)%N
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-11:]+deck[:-11]
        plant.append(ct)
    control=screen(plant,30,11,key)
    assert control['witness']
    data=json.loads(prior.read_bytes())
    pairs=[p for p,b in zip(data['pairs'],data['tiled']) if b['excess']<=0]
    assert len(pairs)==270
    with ThreadPoolExecutor(max_workers=min(12,os.cpu_count() or 1)) as pool:
        result=list(pool.map(lambda p:screen(rows,*p),pairs))
    excluded=[(r['d'],r['s']) for r in result if r['witness'] is None]
    print('Excluded',len(excluded),excluded,flush=True)
    paths=[src,prior,Path(__file__),HERE/'naugam_anchor_pairs.c',native]
    out=dict(results=result,control=control,key_sha256=hashlib.sha256(bytes(key)).hexdigest(),
             coords='full raw0 header inclusive [0,len) all nine; retrospective',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':
    main()
