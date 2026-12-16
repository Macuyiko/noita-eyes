"""Arc consistency on common reset, two entry charts, and paired slots."""
import hashlib
import json
import multiprocessing
from pathlib import Path
import random

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse.csgraph import connected_components
from naugam_anchor_transport import forward,future,INF
from naugam_reverse_transport import HERE,SOURCE,ROWS,HIST,TAIL,CONTROL,SHIFT

def unique(dom):
    # A perfect matching can exchange a matched edge along an alternating cycle.
    r,c=linear_sum_assignment(~dom)
    if not dom[r,c].all():return False
    _,cl=connected_components(dom[:,c],directed=True,connection='strong')
    dom[:,c] &= cl[:,None]==cl[None,:]
    return True

def build(h,t,other,d,s):
    reach=np.array([[forward(c,row,41,d,s)<INF for c in range(83)] for row in h])
    ends=np.array([[future(c,row,41,d,s) for c in range(83)] for row in t])
    root=np.ones((83,83),dtype=bool)
    for row in other:
        for c in set(row):root[c]&=future(c,row,41,d,s)
    return root,ends,reach

def solve(data,pairs):
    root,ends,reach=data
    root=root.copy(); ends=ends.copy()
    for iteration in range(1000):
        before=root.sum()+ends.sum()
        for dom in (root,*ends):
            if not unique(dom):return dict(feasible=False,iteration=iteration)
        for side in range(2):
            ends[side]&=(reach[side]&root[:,:,None]).any(axis=1)
            root&=(reach[side]&ends[side,:,None,:]).any(axis=2)
        for a,b in pairs:
            inter=ends[0,a]&ends[1,b]
            ends[0,a]=inter;ends[1,b]=inter
        if before==root.sum()+ends.sum():
            return dict(feasible=True,iteration=iteration,root_edges=int(root.sum()))
    raise AssertionError
def both(h,t,other,d,s):
    data=build(h,t,other,d,s)
    mapping=set(zip(t[0][:33],t[1][:33]))
    return [solve(data,p) for p in ([],mapping)]
def evaluate(d):
    s=(41-d)%83
    other=[r[:0:-1] for n,r in ROWS.items() if n not in ('E4','W4')]
    return dict(d=d,s=s,target=both(HIST,TAIL,other,d,s),control=both(CONTROL,TAIL,other,d,s))
def plant():
    rng=random.Random(1882);root=rng.sample(range(83),83)
    def emit(w):
        a=root[:]; out=[]
        for i in w:
            out.append(a[i]);j=(i+33)%83
            a[i],a[j]=a[j],a[i];a=a[-8:]+a[:-8]
        return out
    common=rng.choices(range(41),k=33)
    h=[];t=[]
    for hist,tail in zip(HIST,TAIL):
        w=emit(rng.choices(range(41),k=len(hist))+common+rng.choices(range(41),k=len(tail)-33))
        h.append(w[:len(hist)]);t.append(w[len(hist):])
    other=[emit(rng.choices(range(41),k=len(row)-1)) for n,row in ROWS.items() if n not in ('E4','W4')]
    result=both(h,t,other,33,8)
    assert all(x['feasible'] for x in result)
    return dict(result=result,key=hashlib.sha256(bytes(root+[33,8,41])).hexdigest())
if __name__=='__main__':
    gate=plant()
    with multiprocessing.Pool(8) as pool:
        results=pool.map(evaluate,range(1,83),chunksize=1)
    print(json.dumps(dict(results=results,gate=gate,shift=SHIFT,frame='same reverse reset and 33 H3 ties as naugam_reverse_transport; other seven full reverse bodies; all targets exposed',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE,Path(__file__),HERE/'naugam_anchor_transport.py',HERE/'naugam_reverse_transport.py')})))
