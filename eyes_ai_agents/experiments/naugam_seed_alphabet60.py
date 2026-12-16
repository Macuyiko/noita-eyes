"""Timestamp Naugam tests with arbitrary 60-head plaintext alphabet and no guard."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from naugam_seed_free_heads import ROOT,FIXED,WEEKS,root


@njit
def scan(data,lengths,start,stop,K):
    hits=[]
    far=0
    for seed in range(start,stop):
        a=root(seed)
        for d,s in ((30,11),(33,8)):
            used=np.zeros(83,np.uint8)
            count=0;depth=0
            for panel,n in enumerate(lengths):
                deck=a.copy()
                pos=np.empty(83,np.int64)
                for j in range(83):pos[deck[j]]=j
                off=0
                for t in range(n):
                    c=data[panel,t]
                    u=pos[c];h=(u+off)%83
                    if not used[h]:
                        count+=1
                        if count>K:break
                        used[h]=1
                    depth+=1
                    v=(u+d)%83
                    pos[c]=v;pos[deck[v]]=u
                    deck[u],deck[v]=deck[v],deck[u]
                    off=(off+s)%83
                if count>K:break
            far=max(far,depth)
            if count<=K:hits.append((seed,d,s,count))
    return hits,far


def arrays(rows):
    # Seven training panels before the W4 and E5 transfer check.
    order=(0,3,4,5,6,1,2,7,8)
    lengths=np.array([len(rows[i]) for i in order])
    data=np.zeros((9,max(lengths)),dtype=np.int64)
    for i,j in enumerate(order):data[i,:lengths[i]]=rows[j]
    return data,lengths


def main():
    source=ROOT/'data/corpus.json'
    rows=list(json.loads(source.read_text())['full'].values())
    rng=np.random.default_rng(191701)
    ren=rng.permutation(83).tolist()
    results={}
    for start in (0,1):
        for name,allrows in [('eyes',rows),('rename',[[ren[c] for c in r] for r in rows])]:
            data,n=arrays([r[start:] for r in allrows])
            results[f'{start}/{name}']=[scan(data,n,b,b+604800,60) for b in WEEKS]
            print(start,name,results[f'{start}/{name}'],flush=True)
    plants=[]
    for j,b in enumerate(WEEKS):
        d,s=FIXED[j];seed=b+124681
        H=rng.choice(83,60,replace=False).tolist()
        rootdeck=root(seed).tolist()
        ct=[]
        for r in rows:
            a=rootdeck.copy()
            out=[]
            for h in rng.choice(H,len(r)):
                out.append(a[h]);k=(h+d)%83;a[h],a[k]=a[k],a[h]
                a=a[-s:]+a[:-s]
            ct.append(out)
        keys,depth=scan(*arrays(ct),b,b+604800,60)
        assert keys==[(seed,d,s,60)]
        plants.append(dict(key=hashlib.sha256(bytes(rootdeck+[d,s]+H)).hexdigest(),recovered=keys,doubles=sum(a==b for r in ct for a,b in zip(r,r[1:]))))
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=results,plants=plants,rename=ren,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,path.with_name('naugam_seed_free_heads.py'))},order=[0,3,4,5,6,1,2,7,8],frame='raw0 and raw1 all panels. Previously exposed. Rejection upon reading a 61st distinct slot.')))
if __name__=='__main__':main()
