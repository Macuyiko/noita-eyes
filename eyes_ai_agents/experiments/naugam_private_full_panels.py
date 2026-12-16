"""Try complete private physical decks before hunting local marked-card obstructions."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from numba import njit
from naugam_root_neighbors import control

@njit
def grade(root,word):
    deck=root.copy()
    pos=np.empty(83,np.int64)
    for i,c in enumerate(deck):pos[c]=i
    score=0
    for t,c in enumerate(word):
        i=pos[c];h=(i+8*t)%83
        if h>=41:score+=4+min(83-h,h-40,5)
        j=(i+33)%83
        partner=deck[j];pos[c]=j;pos[partner]=i
        deck[i],deck[j]=partner,c
    return score

@njit(nogil=True)
def seek(word,seed,base):
    np.random.seed(seed)
    best=base.copy()
    low=grade(best,word)
    for step in range(500000):
        if low==0:break
        if step%25000==0:
            d=best.copy();score=low
        i,j=np.random.randint(83),np.random.randint(83)
        d[i],d[j]=d[j],d[i]
        val=grade(d,word)
        if val<low:
            best=d.copy();low=val
        temp=.18+2.7*(1-step%25000/25000)**2
        if val<=score or np.random.rand()<np.exp((score-val)/temp):score=val
        else:d[i],d[j]=d[j],d[i]
    return best,low

def replay(root,row):
    deck=list(root);heads=[]
    for c in row:
        i=deck.index(c);heads.append(i)
        j=(i+33)%83;deck[i],deck[j]=deck[j],deck[i];deck=deck[-8:]+deck[:-8]
    deck=list(root);out=[]
    for h in heads:
        out.append(deck[h]);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
    assert out==list(row)
    return heads

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',Path(__file__),here/'naugam_root_neighbors.py']
    raw=json.loads(files[0].read_bytes())['full']
    rows={n:w[1:] for n,w in raw.items()}
    plant,key=control(list(rows.values()),33,8,41)
    assert all(max(replay(key,row))<=40 for row in plant)
    rng=np.random.default_rng(2009)
    start=[rng.permutation(83) for _ in range(12)]
    seek(np.array(plant[0]),2009,start[0])
    result={}
    with ThreadPoolExecutor(12) as pool:
        for name,row in [('plant-longest',max(plant,key=len)),*rows.items()]:
            ws=np.array(row)
            fits=list(pool.map(lambda i:seek(ws,2009+i,start[i]),range(12)))
            deck,cost=min(fits,key=lambda v:v[1])
            hs=replay(deck.tolist(),row);assert (cost==0)==(max(hs)<=40)
            result[name]=dict(cost=cost,perfect=sum(x==0 for _,x in fits),deck=deck.tolist(),heads=hs,outside=sum(i>40 for i in hs))
            print(name,cost,result[name]['perfect'],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,geometry=[83,33,8,41],coordinates='Each full raw[1,end) with its own arbitrary initial deck. No PT ties. Retrospective. 12 restarts x 500000 swaps per panel and longest planted control. No search failure is an exclusion.',plant_hash=sha256(bytes(max(plant,key=len))).hexdigest(),hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
