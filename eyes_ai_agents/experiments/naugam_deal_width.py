"""Guard-free widths at the quoted glibc seed with free deal and private cut."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from numba import njit
from naugam_successive_deals import deals
from naugam_seed_free_heads import origins

source=Path(__file__).parent.parent/"data/corpus.json"
seed=1792547164
rows=list(json.loads(source.read_bytes())["full"].values())

@njit
def pop(x):
    x=x-((x>>1)&0x5555555555555555)
    x=(x&0x3333333333333333)+((x>>2)&0x3333333333333333)
    x=(x+(x>>4))&0x0f0f0f0f0f0f0f0f
    return ((x*0x0101010101010101)>>56)&127

@njit
def turn(lo,hi):
    return ((lo<<1)&((1<<42)-1))+(hi>>40),((hi<<1)&((1<<41)-1))+(lo>>41)

@njit
def assignment(widths,cap):
    reachable=np.zeros(512,np.uint8)
    reachable[0]=1
    for mask in range(511):
        if not reachable[mask]:continue
        p=pop(mask)
        for j in range(9):
            if not (mask>>j)&1 and widths[p,j]<=cap:
                reachable[mask|(1<<j)]=1
    return reachable[511]!=0

@njit
def scan(ds,data,lengths,drange,srange):
    bounds=np.zeros((len(drange),len(srange),3),np.int64)
    for di,d in enumerate(drange):
        z=np.zeros((9,9,data.shape[1]),np.int64)
        for p in range(9):
            for j in range(9):
                z[p,j,:lengths[p]]=origins(ds[j],data[p,:lengths[p]],d)
        for si,s in enumerate(srange):
            masks=np.zeros((2,9,2),np.int64)
            widths=np.zeros((9,9),np.int64)
            for p in range(9):
                best=83
                for j in range(9):
                    used=np.zeros(83,np.uint8)
                    for t in range(lengths[p]):used[(z[p,j,t]+t*s)%83]=1
                    gap=0;longest=0
                    for i in range(166):
                        if used[i%83]:gap=0
                        else:
                            gap+=1
                            longest=max(longest,gap)
                    widths[p,j]=83-longest
                    best=min(best,83-longest)
                    if p in (4,5):
                        for i in range(83):
                            if used[i]:masks[p-4,j,i//42]|=1<<(i%42)
                bounds[di,si,0]=max(bounds[di,si,0],best)
            cap=bounds[di,si,0]
            while not assignment(widths,cap):cap+=1
            bounds[di,si,2]=cap
            pair=83
            for j in range(9):
                lo,hi=masks[1,j]
                for shift in range(83):
                    for i in range(9):
                        pair=min(pair,pop(lo|masks[0,i,0])+pop(hi|masks[0,i,1]))
                    lo,hi=turn(lo,hi)
            bounds[di,si,1]=pair
    return bounds


def run(ds,rs,drange,srange):
    lens=np.array([len(r) for r in rs])
    data=np.zeros((9,max(lens)),np.int64)
    for p,r in enumerate(rs):data[p,:len(r)]=r
    b=scan(ds,data,lens,np.array(drange),np.array(srange))
    res=[]
    for i in range(3):
        v=b[:,:,i];a,j=np.unravel_index(v.argmin(),v.shape)
        res.append(dict(minimum=int(v.min()),nonzero_D_minimum=int(v[1:].min()),movement=[drange[a],srange[j]],width60=int((v<=60).sum())))
    return res


def physical(deck,row,d,s):
    a=deck.tolist()
    result=set()
    for c in row:
        i=a.index(c);result.add(i)
        j=(i+d)%83
        a[i],a[j]=a[j],a[i]
        a=a[-s:]+a[:-s] if s else a
    return result


def audit(ds,rs,result):
    d,s=result[0]["movement"]
    sets=[[physical(deck,r,d,s) for deck in ds] for r in rs]
    width=max(min(max((h+k)%83 for h in hs)+1 for hs in group for k in range(83)) for group in sets)
    assert width==result[0]["minimum"]
    d,s=result[1]["movement"]
    a=[physical(deck,rs[4],d,s) for deck in ds]
    b=[physical(deck,rs[5],d,s) for deck in ds]
    pair=min(len(x|{(h+k)%83 for h in y}) for x in a for y in b for k in range(83))
    assert pair==result[1]["minimum"]
    from itertools import permutations
    d,s=result[2]["movement"]
    widths=[[min(max((h+k)%83 for h in hs)+1 for k in range(83))
             for hs in [physical(deck,r,d,s) for deck in ds]] for r in rs]
    cap=result[2]["minimum"]
    order=next(order for order in permutations(range(9)) if all(widths[p][j]<=cap for p,j in enumerate(order)))
    result[2]["order"]=list(order)
    cuts=[]
    for p,j in enumerate(order):
        hs=physical(ds[j],rs[p],d,s)
        cut=next(k for k in range(83) if all((h+k)%83<cap for h in hs))
        assert max(physical(np.roll(ds[j],cut),rs[p],d,s))<cap
        cuts.append(cut)
    result[2]["cuts"]=cuts

if __name__=="__main__":
    keys=deals(seed);report={}
    for mode in range(2):
        for frame in (0,1):
            rs=[r[frame:] for r in rows]
            result=run(keys[mode],rs,range(83),range(83))
            audit(keys[mode],rs,result)
            report[str((mode,frame))]=result
            print(mode,frame,result,flush=True)
    rng=np.random.default_rng(1997)
    synthetic=[]
    order=rng.permutation(9)
    for j,r in zip(order,rows):
        deck=np.roll(keys[1,j],int(rng.integers(83))).tolist();word=[]
        for i in rng.integers(0,37,len(r)):
            word.append(deck[i]);v=(i+33)%83
            deck[i],deck[v]=deck[v],deck[i]
            deck=deck[-8:]+deck[:-8]
        synthetic.append(word)
    plant=run(keys[1],synthetic,range(83),range(83))
    audit(keys[1],synthetic,plant)
    assert max(x["minimum"] for x in plant)<=37
    print("plant",plant)
    paths=[source,Path(__file__),Path(__file__).with_name("naugam_seed_free_heads.py"),Path(__file__).with_name("naugam_successive_deals.py")]
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=report,plant=plant,seed=seed,plant_hash=sha256(json.dumps(synthetic).encode()).hexdigest(),coordinates="Raw0 and raw1 all nine separately. Two-panel union computed on E3/W3, arbitrary cut and deal reuse; contiguous minimum exact with reuse. No guard, no PT ties, entire corpus exposed.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))

