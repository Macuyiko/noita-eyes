"""Seek physical examples of each surviving optimal E4/E5 mask."""
import json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
from numba import njit
from naugam_common_circle_witness import tape,here,source

@njit
def score(deck,a,b,edits):
    delta=np.abs(tape(deck,a)-tape(deck,b))
    dist=np.minimum(delta,83-delta)
    bad=np.sum((dist!=0)!=edits)
    return 32*bad+np.sum(np.minimum(dist,8)*(~edits))

@njit(nogil=True)
def seek(base,a,b,edits,seed):
    labels=np.unique(np.concatenate((a,b)))
    np.random.seed(seed)
    best=base.copy();low=score(best,a,b,edits)
    if low==0:return best
    for run in range(20):
        cur=best.copy() if run%4 else np.random.permutation(83)
        curr=score(cur,a,b,edits)
        for t in range(12000):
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
            sc=score(new,a,b,edits)
            if sc==0:return new
            if sc<low:low=sc;best=new.copy()
            if sc<=curr or np.random.rand()<np.exp((curr-sc)/(0.3+10*(1-t/12000)**2)):
                cur=new;curr=sc
    return best

if __name__=="__main__":
    masks_file=here/"naugam_east_optimal_sites.json"
    masks=json.loads(masks_file.read_bytes())["remaining"]
    previous=here/"naugam_common_circle_minima.json"
    base=np.array(json.loads(previous.read_bytes())["results"]["E4/E5"]["deck"])
    rows=json.loads(source.read_bytes())["full"]
    a,b=[np.array(rows[n][21:43]) for n in ("E4","E5")]
    def run(index):
        goal=np.isin(np.arange(22),masks[index])
        d=seek(base,a,b,goal,2000000+index)
        if not np.array_equal(tape(d,a)!=tape(d,b),goal):return None
        deck=d.tolist()
        for c in reversed(rows["E4"][1:21]):
            h=deck.index(c);v=(h-1)%83
            deck[h],deck[v]=deck[v],deck[h]
        tapes=[]
        for n in ("E4","E5"):
            cur=deck[:];inputs=[]
            for c in rows[n][1:43]:
                h=cur.index(c);inputs.append(h);j=(h+1)%83
                cur[h],cur[j]=cur[j],cur[h];cur=cur[-8:]+cur[:-8]
            tapes.append(inputs)
        sites=[i+1 for i,(x,y) in enumerate(zip(*tapes)) if x!=y]
        assert sites==[21+t for t in masks[index]]
        return dict(sites=sites,deck=deck)
    with ThreadPoolExecutor(max_workers=12) as pool:
        fits=list(pool.map(run,range(len(masks))))
    print("Physical masks",sum(v is not None for v in fits),"/",len(masks))
    paths=[source,previous,masks_file,Path(__file__),here/"naugam_common_circle_witness.py"]
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(fits=fits,coordinates="Raw1 common reset; targets raw[21,43); normalized circular swap physical replay, unrestricted heads. Missing key is inconclusive.",
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
