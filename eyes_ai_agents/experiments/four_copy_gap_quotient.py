"""Exact cycle-shape support of the two gap words, cancelling the common 23 moves."""
from collections import Counter
import hashlib
from itertools import permutations
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import rows_for
from insertion_cycle_bounds import components,minimum

HERE=Path(__file__).resolve().parent


def partitions(n,low=2):
    if not n:yield ()
    for k in range(low,n+1):
        for rest in partitions(n-k,k):yield (k,*rest)


def placement(shape,orientations):
    # Number each alternating bipartite cycle consecutively. Its two-step
    # action on the even vertices has the indicated cycle length.
    slots=[[],[]];base=0
    for length in shape:
        for i in range(2*length):
            block=[base+(i+j)%(2*length) for j in range(3)]
            if len(set(block))==3:slots[i%2].append(sum(1<<x for x in block))
        base+=2*length
    def dfs(j,used):
        if j==len(orientations):return []
        for mask in slots[orientations[j]]:
            if used&mask:continue
            rest=dfs(j+1,used|mask)
            if rest is not None:return [mask,*rest]
        return None
    return dfs(0,0)


@njit
def histogram(rows):
    n=rows.shape[1];ws=np.zeros((1,n),np.int64);ws[0]=np.arange(n)
    short=np.zeros((128,n),np.int64)
    for k in range(12):
        nxt=np.empty((2*len(ws),n),np.int64)
        for i in range(len(ws)):
            for b in range(2):nxt[2*i+b]=rows[b,ws[i]]
        ws=nxt
        if k==6:short=ws.copy()
    counts=np.zeros(n+1,np.int64)
    for a in short:
        for b in ws:
            distance=0
            for z in range(n):distance+=a[z]!=b[z]
            counts[distance]+=1
    return counts


def verify_small():
    # For every small quotient, separately enumerate all possible assignments
    # of four disjoint 3-node paths on actual W and E slots.
    for n in range(2,9):
        for shape in partitions(n):
            perm=[]
            for length in shape:
                i=len(perm);perm.extend(range(i+1,i+length));perm.append(i)
            options=[[(1<<i|1<<perm[i],1<<i) for i in range(n)],
                     [(1<<perm[i],1<<i|1<<perm[i]) for i in range(n)]]
            def match(j,left,right):
                if j==4:return True
                return any(not (left&a or right&b) and match(j+1,left|a,right|b)
                           for a,b in options[int(j==3)])
            assert match(0,0,0)==(placement(shape,[0,0,0,1]) is not None)


def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    w,e=data['W1'],data['E2']
    pre=dict(zip(w[34:57],e[39:62]));post=dict(zip(w[64:87],e[74:97]))
    for wm,em,f in [(34,39,pre),(64,74,post)]:
        assert len(f)==len(set(f.values())) and all(f[w[wm+i]]==e[em+i] for i in range(23))
    paths,closed=components(83,pre,post)
    assert not closed
    orientations=[s[0]//83 for s in paths if len(s)==3]
    assert sorted(orientations)==[0,0,0,1]
    assert max(map(len,paths))==3 and sum(len(s)==2 for s in paths)==28
    verify_small()
    # >=16 moved: each previous 3-node interval blocks at most five start
    # points for the next (even counting both sides). Thus 3 prior intervals
    # exclude at most 15 candidate starts of a specified parity.
    # After the four long paths fit, each oriented 2-node path has 83
    # candidates. Each occupied vertex forbids at most one; at the last
    # placement only 12+27*2=66 vertices have been occupied.
    classes={}
    for n in range(16):
        classes[n]=[list(s) for s in partitions(n) if placement(s,orientations) is not None]
    low=minimum(83,pre,post)
    assert low['moved']==7 and low['swaps']==4
    hist={s:histogram(np.array(rows_for(s))).tolist() for s in range(1602763853,1602763869)}
    assert all(sum(h)==128*4096 for h in hist.values())
    # Actual deck maps send positions to labels. The pre/post relative
    # label map quotient is conjugate to the product of the two gap actions.
    rng=random.Random(1622);controls=[]
    for _ in range(64):
        A,B,T,W,E=[np.array(rng.sample(range(83),83)) for _ in range(5)]
        pre_map=B[np.argsort(A)]
        post_map=B[T[E]][np.argsort(A[T[W]])]
        frame=B[T]
        observed=post_map[np.argsort(pre_map)]
        predicted=frame[E[np.argsort(W)]][np.argsort(frame)]
        assert np.array_equal(predicted,observed)
        controls.append(hashlib.sha256(np.array([A,B,T,W,E]).tobytes()).hexdigest())
    print([(n,len(classes[n]),sum(1 for _ in partitions(n))) for n in classes])
    print('lowest distances', [next(i for i,v in enumerate(h) if v) for h in hist.values()])
    files=[source,Path(__file__),HERE/'insertion_cycle_bounds.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(pre=pre,post=post,paths=paths,allowed_small=classes,minimum=low,histograms=hist,controls=controls,raw='W1[34:57)/[64:87), E2[39:62)/[74:97)',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
