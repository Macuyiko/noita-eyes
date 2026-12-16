"""Physical search for a witness attaining the E4/E5 rooted-swap lower bound."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from numba import njit
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).parent
source=here.parent/"data/corpus.json"
previous=here/"naugam_common_circle_minima.json"
proof=here/"naugam_common_circle_bounds.json"

@njit
def tape(deck,word):
    a=deck.copy()
    pos=np.empty(83,np.int64)
    for h,c in enumerate(a):pos[c]=h
    result=np.empty(len(word),np.int64)
    for t,c in enumerate(word):
        h=pos[c];j=(h+1)%83
        pos[c]=j;pos[a[j]]=h
        a[h],a[j]=a[j],a[h]
        result[t]=h
    return result

@njit
def cost(deck,a,b):
    x=tape(deck,a);y=tape(deck,b)
    delta=np.abs(x-y)
    return 32*np.sum(delta!=0)+np.minimum(np.minimum(delta,83-delta),7).sum()

@njit(nogil=True)
def seek(deck,a,b,labels,seed,goal):
    np.random.seed(seed)
    best=deck.copy();low=cost(best,a,b)
    for restart in range(24):
        cur=best.copy() if restart%5 else np.random.permutation(83)
        curr=cost(cur,a,b)
        for t in range(8000):
            new=cur.copy()
            c=labels[np.random.randint(len(labels))]
            x=np.where(cur==c)[0][0]
            other=labels[np.random.randint(len(labels))]
            y=(np.where(cur==other)[0][0]+np.random.randint(-2,3))%83
            if np.random.rand()<0.5:new[x],new[y]=new[y],new[x]
            else:
                if x<y:new[x:y]=cur[x+1:y+1]
                else:new[y+1:x+1]=cur[y:x]
                new[y]=c
            sc=cost(new,a,b)
            if np.sum(tape(new,a)!=tape(new,b))<=goal:return new
            if sc<low:low=sc;best=new.copy()
            temp=0.25+9*(1-t/8000)**2
            if sc<=curr or np.random.rand()<np.exp((curr-sc)/temp):
                cur=new;curr=sc
    return best

if __name__=="__main__":
    r=json.loads(source.read_bytes())["full"]
    base=np.array(json.loads(previous.read_bytes())["results"]["E4/E5"]["deck"])
    goal=json.loads(proof.read_bytes())["results"]["E4/E5"]["lower"]
    a,b=(np.array(r[n][21:43]) for n in ("E4","E5"))
    labels=np.unique(np.r_[a,b])
    with ThreadPoolExecutor(max_workers=12) as pool:
        candidates=list(pool.map(lambda seed:seek(base,a,b,labels,seed,goal),range(1999000,1999012)))
    root=min([base]+candidates,key=lambda d:np.sum(tape(d,a)!=tape(d,b))).tolist()
    edits=(21+np.flatnonzero(tape(np.array(root),a)!=tape(np.array(root),b))).tolist()
    reset=root[:]
    for c in reversed(r["E4"][1:21]):
        h=reset.index(c);j=(h-1)%83;reset[h],reset[j]=reset[j],reset[h]
    def physical(row):
        deck=reset[:];out=[]
        for c in row:
            h=deck.index(c);out.append(h);j=(h+1)%83
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-8:]+deck[:-8]
        return out
    x,y=[physical(r[n][1:43]) for n in ("E4","E5")]
    assert edits==[i+1 for i,(u,v) in enumerate(zip(x,y)) if u!=v] and len(edits)>=goal
    print(goal,edits,flush=True)
    paths=(source,previous,proof,Path(__file__))
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(root=reset,edits_raw=edits,coordinates="Common body reset raw1; physical raw[1,43), normalized D1 replay S8. Post hoc witness search with no alphabet restriction.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
