"""Cap the common readable alphabet for the tie-free period-six repeat survivor."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import numpy as np
from numba import njit
HERE=Path(__file__).resolve().parent

def maximal_masks(k):
    # A maximal independent subset of the 83-cycle has only gaps 2 or 3.
    m=83-2*k
    for rest in combinations(range(1,k),m-1):
        special=(0,)+rest
        if any(tuple(sorted((v-z)%k for v in special))<special for z in rest):continue
        pos=0;h=np.zeros(83,np.uint8)
        for i in range(k):
            h[pos]=1;pos+=2+(i in special)
        assert pos==83
        yield h

@njit
def augment(c,opts,seen,owner):
    for x in range(83):
        if opts[c,x] and seen[x]==0:
            seen[x]=1
            if owner[x]<0 or augment(owner[x],opts,seen,owner):
                owner[x]=c;return True
    return False

@njit
def fit(h,row,phase):
    opts=np.ones((83,83),np.uint8)
    pos=0;used=np.zeros(83,np.uint8)
    for t,c in enumerate(row):
        used[c]=1
        for x in range(83):opts[c,x]&=h[(x-pos)%83]
        pos+=1 if (t+phase)%6==0 else -1
    count=opts.sum(axis=1)
    if count.min()==0:return False
    owner=np.full(83,-1)
    for c in np.argsort(count):
        if used[c] and not augment(c,opts,np.zeros(83,np.uint8),owner):return False
    return True

def replay(h,data):
    from scipy.optimize import linear_sum_assignment
    roots={};inputs={};phases={}
    for p,row in data.items():
        for z in range(6):
            pos=0;ok=np.ones((83,83),dtype=bool)
            for t,c in enumerate(row):
                ok[c]&=h[(np.arange(83)-pos)%83].astype(bool)
                pos+=1 if (t+z)%6==0 else -1
            r,x=linear_sum_assignment(~ok)
            if np.all(ok[r,x]):break
        else:raise AssertionError(p)
        root=np.empty(83,dtype=int);root[x]=r
        deck=root.copy();word=[]
        for t,c in enumerate(row):
            slot=int(np.flatnonzero(deck==c)[0]);assert h[slot]
            word.append(slot)
            deck=np.roll(deck,-(1 if (t+z)%6==0 else -1))
        pos=0
        for t,v in enumerate(word):
            assert root[(v+pos)%83]==row[t]
            pos+=1 if (t+z)%6==0 else -1
        roots[p]=root.tolist();inputs[p]=word;phases[p]=z
    assert not np.any(h*np.roll(h,1))
    key=dict(roots=roots,phases=phases,heads=np.flatnonzero(h).tolist())
    return dict(key=key,inputs=inputs,key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())

def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    row=np.array(data['E3']);rng=np.random.default_rng(1677)
    results=[];plants=[];witnesses={};tries=0
    for k in (41,40,39):
        tested=passed=whole=0
        for h in maximal_masks(k):
            if tested==0:
                root=rng.permutation(83);pos=0;ph=int(rng.integers(6));cells=[]
                for t in range(len(row)):
                    cells.append(root[(int(rng.choice(np.flatnonzero(h)))+pos)%83])
                    pos+=1 if (t+ph)%6==0 else -1
                assert fit(h,np.array(cells),ph)
                plants.append([root.tolist(),h.tolist(),ph])
            tested+=1
            if any(fit(h,row,z) for z in (0,1,2)):
                passed+=1
                joint=all(any(fit(h,np.array(data[p]),z) for z in range(6))
                           for p in ('W1','E1','W3','E2','W2','W4','E4','E5'))
                if joint:
                    whole+=1
                    if k not in witnesses:
                        witnesses[k]=replay(h,data)
                    if k==39 and 37 not in witnesses:
                        for a,b in combinations(np.flatnonzero(h),2):
                            narrow=h.copy();narrow[a]=narrow[b]=0
                            tries+=1
                            if all(any(fit(narrow,np.array(data[p]),z) for z in range(6))
                                   for p in ('E3','W1','E1','W3','E2','W2','W4','E4','E5')):
                                witnesses[37]=replay(narrow,data)
                                break
        results.append([k,tested,passed,whole]);print(k,tested,passed,whole,flush=True)
    # Verify pruning of the other E3 phases from the raw repeats.
    for z in range(6):
        w=[0]
        for t in range(len(row)):w.append(w[-1]+(1 if (t+z)%6==0 else -1))
        ok=all((w[t]-w[s])%83 not in (1,82) for t,s in combinations(range(len(row)),2) if row[t]==row[s])
        assert ok==(z in (0,1,2))
    print("replayed",list(witnesses),"subset tries",tries)
    out=dict(witnesses=witnesses,subset_trials=tries,results=results,scope='Full corpus, unrestricted private roots, six-step normalized +1,-1,-1,-1,-1,-1. All maximal guarded read sets of sizes 39..41, up to rotation. Necessary for any common read set at least39.',
             plant_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
