"""Nine consecutive glibc FY deals, independently initialized or cumulatively shuffled."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from numba import njit
from naugam_seed_free_heads import root, WEEKS, FIXED

@njit
def deals(seed):
    r=np.empty(344+9*82,np.int64)
    r[0]=max(seed,1)
    for i in range(1,31):r[i]=r[i-1]*16807%2147483647
    for i in range(31,34):r[i]=r[i-31]
    for i in range(34,len(r)):r[i]=(r[i-31]+r[i-3])&0xffffffff
    result=np.empty((2,9,83),np.int64)
    prev=np.arange(83)
    for j in range(9):
        p=np.arange(83)
        for i in range(82,0,-1):
            k=(r[344+82*j+82-i]>>1)%(i+1)
            p[i],p[k]=p[k],p[i]
        result[0,j]=p
        prev=prev[p]
        result[1,j]=prev
    return result

@njit
def depth(deck,row,d,s):
    cards=deck.copy()
    pos=np.empty(83,np.int64)
    for i in range(83):pos[cards[i]]=i
    marked=np.zeros(83,np.int8)
    delta=(d+s)%83
    off=0
    for t,c in enumerate(row):
        u=pos[c];h=(u+off)%83
        if marked[(h+delta)%83] or marked[(h-delta)%83]:return t
        marked[h]=1
        v=(u+d)%83
        pos[c]=v;pos[cards[v]]=u
        cards[u],cards[v]=cards[v],cards[u]
        off=(off+s)%83
    return len(row)

@njit(nogil=True)
def scan(lo,hi,words,starts):
    deepest=np.zeros((len(words),2),np.int64)
    hits=[]
    for seed in range(lo,hi):
        sets=deals(seed)
        for mode in range(2):
            for j in range(9):
                for move in range(2):
                    d=30 if move==0 else 33
                    s=11 if move==0 else 8
                    for a in range(len(words)):
                        w=words[a,starts[a]:]
                        k=depth(sets[mode,j],w,d,s)
                        deepest[a,mode]=max(k,deepest[a,mode])
                        if k==len(w):hits.append((a,seed,mode,j,move))
    return deepest,hits


def positive(lengths,seed,mode,d,s):
    rng=np.random.default_rng(seed)
    decks=deals(seed)[mode]
    order=rng.permutation(9).tolist()
    if order[0]==0:order[0],order[1]=order[1],order[0]
    H=list(range(0,37))
    messages=[];cuts=[]
    for j,n in zip(order,lengths):
        cut=int(rng.integers(83));cuts.append(cut)
        deck=np.roll(decks[j],cut).tolist();out=[]
        for i in rng.choice(H,n):
            out.append(deck[i]);v=(i+d)%83
            deck[i],deck[v]=deck[v],deck[i]
            deck=deck[-s:]+deck[:-s]
        messages.append(out)
    return messages,order,cuts


if __name__=="__main__":
    here=Path(__file__).parent
    source=here.parent/"data/corpus.json"
    rows=list(json.loads(source.read_bytes())["full"].values())
    ren=np.random.default_rng(1996).permutation(83)
    reports=[]
    for z,b in enumerate(WEEKS):
        eks=b+345678
        assert np.array_equal(deals(eks)[0,0],root(eks))
        d,s=FIXED[z]
        ct,order,cuts=positive([len(r)-z for r in rows],eks,z,d,s)
        words=np.array([rows[0],rows[0],ren[rows[0]],ren[rows[0]],([0]*z)+ct[0]])
        starts=np.array([0,1,0,1,z])
        scan(b,b,words,starts)
        pieces=[(i,min(b+604800,i+8400)) for i in range(b,b+604800,8400)]
        with ThreadPoolExecutor(max_workers=12) as pool:
            batches=list(pool.map(lambda p:scan(*p,words,starts),pieces))
        maximum=np.maximum.reduce([v for v,_ in batches]).tolist()
        hits=[list(h) for _,hs in batches for h in hs]
        assert [4,eks,z,order[0],z] in hits
        assignment=[[j for j,deck in enumerate(deals(eks)[z]) if depth(deck,np.array(r),d,s)==len(r)] for r in ct]
        assert assignment==[[j] for j in order]
        assert hits==[[4,eks,z,order[0],z]]
        # Independently validate the full planted assignment at its true parameters.
        assert all(depth(deals(eks)[z,j],np.array(r),d,s)==len(r) for j,r in zip(order,ct))
        out=dict(assignment=assignment,start=b,stop=b+604800,max_depth=maximum,hits=hits,planted_order=order,planted_cuts=cuts,plant_seed=eks,plant_hash=sha256(json.dumps(ct).encode()).hexdigest())
        reports.append(out)
        print(z,maximum,hits,flush=True)
    # Exact quoted seed: no movement parameters inherited from earlier tests.
    named=1792547164
    decks=deals(named)
    quoted=[]
    for frame in (0,1):
        for mode in (0,1):
            w=np.array(rows[0][frame:])
            best=0;hits=[]
            for j,deck in enumerate(decks[mode]):
                for d in range(1,83):
                    for s in range(83):
                        if (d+s)%83==0:continue
                        k=depth(deck,w,d,s)
                        best=max(best,k)
                        if k==len(w):hits.append([j,d,s])
            quoted.append(dict(mode=mode,frame=frame,max_depth=best,hits=hits))
    print("quoted seed",quoted)
    paths=(source,Path(__file__),here/"naugam_seed_free_heads.py")
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(reports=reports,quoted_seed=named,quoted=quoted,coordinates="Full nine canonical panels; E1 gate separately raw0/raw1. Arbitrary origin rotations do not affect guard differences. Two deal modes, nine possible E1 assignments, two fixed moves. Frozen held panels evaluated on the known plant; target gate failures end a branch.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
