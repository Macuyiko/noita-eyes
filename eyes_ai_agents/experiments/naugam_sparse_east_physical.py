"""Search guarded physical decks after undoing the two forced label swaps."""
from hashlib import sha256
from pathlib import Path
import json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from numba import njit
from naugam_private_full_panels import replay

@njit
def grade(d,ws,horizon):
    score=0
    prev=np.zeros(42,np.int64)
    for n in range(2):
        cards=d.copy();pos=np.empty(83,np.int64)
        for i,c in enumerate(cards):pos[c]=i
        for t in range(min(len(ws[n]),horizon)):
            c=ws[n][t];i=pos[c];h=(i+8*t)%83
            if h>=41:score+=4+min(83-h,h-40,5)
            if t<42:
                if n==0:prev[t]=h
                elif h!=prev[t]:score+=6
            j=(i+33)%83;other=cards[j];pos[c]=j;pos[other]=i
            cards[i],cards[j]=other,c
    return score

@njit(nogil=True)
def seek(d,ws,horizon,seed):
    np.random.seed(seed);best=d.copy();low=grade(best,ws,horizon)
    for k in range(300000):
        if low==42:break
        if k%25000==0:
            cur=best.copy();score=low
        i,j=np.random.randint(83),np.random.randint(83)
        cur[i],cur[j]=cur[j],cur[i]
        val=grade(cur,ws,horizon)
        if val<low:best=cur.copy();low=val
        temp=.18+2.6*(1-k%25000/25000)**2
        if val<=score or np.random.rand()<np.exp((score-val)/temp):score=val
        else:cur[i],cur[j]=cur[j],cur[i]
    return best,low

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_sparse_east_bound.json',here/'naugam_private_full_panels.py',Path(__file__)]
    rows=json.loads(files[0].read_bytes())['full'];r=json.loads(files[1].read_bytes());assert r['lower']==7
    p={int(k):v for k,v in r['relative_map'].items()}
    ws=(np.array(rows['E4'][1:]),np.array([p.get(c,c) for c in rows['E5'][1:]]))
    rng=np.random.default_rng(2012);base=rng.permutation(83);output={}
    with ThreadPoolExecutor(12) as pool:
        for horizon in [42,56,70,90,118]:
            seek(base,ws,horizon,2012)
            starts=[base]*18+[rng.permutation(83) for _ in range(6)]
            fits=list(pool.map(lambda i:seek(starts[i],ws,horizon,2012+i),range(24)))
            best,low=min(fits,key=lambda v:v[1]);d=best.tolist()
            heads=[replay(root,rows[n][1:1+horizon]) for root,n in [(d,'E4'),([p.get(c,c) for c in d],'E5')]]
            edits=[i+1 for i,(l,rh) in enumerate(zip(heads[0][:42],heads[1][:42])) if l!=rh]
            bad=sum(h>40 for hs in heads for h in hs)
            assert (low==42)==(len(edits)==7 and not bad)
            if low==42:assert edits in r['masks_raw']
            output[horizon]=dict(deck_E4=d,edits=edits,outside=bad,perfect=sum(sc==42 for _,sc in fits),score=low)
            print(horizon,edits,bad,output[horizon]['perfect'],flush=True)
            if low!=42:break
            base=best
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=output,coords="D33 right S8, K41. Common body inputs raw[1,23). Optimize seven substitutions only through raw42; fit both prefixes to stated body horizons, 24 runs up to 300000 swaps each; retrospective.",hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
