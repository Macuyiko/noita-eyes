"""Cut-invariant opening slot signatures and exact partial Naugam overlap."""
from hashlib import sha256
from pathlib import Path
from itertools import combinations
from concurrent.futures import ThreadPoolExecutor
import json
import numpy as np
from numba import njit
from naugam_successive_deals import deals
from naugam_seed_free_heads import origins,WEEKS
source=Path(__file__).parent.parent/"data/corpus.json"
rows=json.loads(source.read_bytes())["full"]
panels=[["E1","W1","E2"],["E4","W4","E5"]]
prefixes=[np.array(rows[g[0]][1:k+1]) for g,k in zip(panels,[24,20])]
assert all(all(rows[n][1:1+len(w)]==w.tolist() for n in group) for group,w in zip(panels,prefixes))

@njit
def masks(pos,word):
    sig=np.zeros(9,np.int64)
    found=np.zeros((3,84),np.int64)
    sizes=np.zeros(3,np.int64)
    for k in range(3):
        for j in range(9):sig[j]=sig[j]*83+(pos[j,word[k+1]]-pos[j,word[0]])%83
        for a in range(9):
            for b in range(a):
                if sig[a]!=sig[b]:continue
                for c in range(b):
                    if sig[c]==sig[a]:
                        found[k,sizes[k]]=(1<<a)|(1<<b)|(1<<c)
                        sizes[k]+=1
    return found,sizes

@njit
def possible(pos,first,second):
    a,na=masks(pos,first);b,nb=masks(pos,second)
    stage=np.zeros((3,3),np.int64)
    for k in range(3):
        stage[k,0]=na[k]>0
        stage[k,1]=nb[k]>0
        for i in range(na[k]):
            for j in range(nb[k]):
                if not a[k,i]&b[k,j]:stage[k,2]=1
    return stage

@njit(nogil=True)
def scan(lo,hi,first,second,ren):
    result=np.zeros((2,2,3,3),np.int64)
    for seed in range(lo,hi):
        a=deals(seed)
        for mode in range(2):
            pos=np.empty((9,83),np.int64)
            for j in range(9):
                for x in range(83):pos[j,a[mode,j,x]]=x
            result[mode,0]+=possible(pos,first,second)
            result[mode,1]+=possible(pos,ren[first],ren[second])
    return result


def partial(ds,group,k,frame):
    best=0;winner=None
    for d in range(83):
        tr=np.array([[origins(deck,np.array(rows[n][frame:k+1]),d)[1-frame:] for deck in ds] for n in group])
        for a,b in combinations(range(3),2):
            delta=(tr[a,:,None,:]-tr[b,None,:,:])%83
            for i,j in zip(*np.where(~np.eye(9,dtype=bool))):
                cnt=np.bincount(delta[i,j],minlength=83)
                number=int(cnt.max())
                if number>best:
                    best=number;winner=[group[a],group[b],int(i),int(j),d,int(cnt.argmax())]
    n,m,i,j,d,shift=winner
    tapes=[]
    for panel,which,cut in [(n,i,0),(m,j,shift)]:
        deck=np.roll(ds[which],cut).tolist();tape=[]
        for c in rows[panel][frame:k+1]:
            h=deck.index(c);v=(h+d)%83
            tape.append(h);deck[h],deck[v]=deck[v],deck[h]
            deck=deck[-11:]+deck[:-11]
        tapes.append(tape[1-frame:])
    assert sum(a==b for a,b in zip(*tapes))==best
    return dict(max_pairs=best,winner=winner)


if __name__=="__main__":
    first,second=[w[:4] for w in prefixes]
    ren=np.random.default_rng(1998).permutation(83)
    scan(10,10,first,second,ren)
    reports=[]
    for start in WEEKS:
        with ThreadPoolExecutor(max_workers=12) as pool:
            batches=list(pool.map(lambda i:scan(i,i+8400,first,second,ren),range(start,start+604800,8400)))
        results=np.sum(batches,axis=0)
        reports.append(results.tolist());print(start,results[:,0].tolist(),flush=True)
    seed=1792547164;ds=deals(seed)
    fits={str((mode,frame)):[partial(ds[mode],group,len(w),frame) for group,w in zip(panels,prefixes)] for mode in range(2) for frame in (0,1)}
    print({k:[q["max_pairs"] for q in v] for k,v in fits.items()})
    # Random private cuts of two master layouts give a controlled pair of full matching triples.
    rng=np.random.default_rng(1998)
    control=np.array([rng.permutation(83) for _ in range(9)])
    for group in [[0,3,5],[2,4,8]]:
        for j in group[1:]:control[j]=np.roll(control[group[0]],int(rng.integers(83)))
    planted=possible(np.argsort(control),first,second)
    assert np.all(planted==1)
    paths=[source,Path(__file__),Path(__file__).with_name("naugam_seed_free_heads.py"),Path(__file__).with_name("naugam_successive_deals.py")]
    out=dict(weeks=WEEKS,counts=reports,partial=fits,seed=seed,control_hash=sha256(control.tobytes()).hexdigest(),coordinates="Timestamp signatures start raw1 with header excluded. Stage order 2,3,4 cells; counts per first/second group and disjoint joint triples. Modes fresh/cumulative, actual/global renaming. Partial positional agreement uses raw[1,25) and raw[1,21) with raw0 optionally processed. Already exposed, necessities only, no held-out prediction.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
