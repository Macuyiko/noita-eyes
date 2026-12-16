"""Track every occurrence of each card along one path in each surviving layout."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from three_cycle_saturated import ROOT,expand

@njit
def path(rows,lens,frame,ends,dbits,H,ordinary,order):
    U=np.uint64;one=U(1);m=U(524287)
    for c in order:
        rlo=~U(0);rhi=m
        for ri,n in enumerate(lens):
            lo=~U(0);hi=m
            for t in range(n-1,frame-1,-1):
                emitted=rows[ri,t]==c
                x=lo;y=hi
                if emitted:x &= ~H[0];y &= ~H[1]
                l=((x>>one)|(y<<U(63))) & ordinary[0]
                h=(y>>one) & ordinary[1]
                for e in range(3):
                    if (x & dbits[e,0]) or (y & dbits[e,1]):
                        l |= ends[e,0];h |= ends[e,1]
                if emitted:l &= H[0];h &= H[1]
                lo=l;hi=h
                if not(lo or hi):return int(c)
            rlo &= lo;rhi &= hi
            if not(rlo or rhi):return int(c)
    return -1

def bits(v):return (v%2**64,v>>64)
def run(rows,frame,p,q,w,H):
    a,b=expand(p,q,w)
    e=[sum(w[:i])-1 for i in (1,2,3)]
    def ary(vals):return np.array(vals,dtype=np.uint64)
    ends=ary([bits(1<<j) for j in e])
    db=ary([bits((1<<a[j])|(1<<b[j])) for j in e])
    lin=ary(bits((1<<83)-1-sum(1<<j for j in e)))
    xx,nn,order=rows
    return path(xx,nn,frame,ends,db,ary(bits(H)),lin,order)

def prepare(rows):
    nn=np.array(list(map(len,rows)));xx=np.zeros((len(rows),max(nn)),np.int64)
    for i,r in enumerate(rows):xx[i,:len(r)]=r
    order=np.argsort(-np.bincount(sum(rows,[]),minlength=83))
    return xx,nn,order

def main():
    source=ROOT/'data/corpus.json'
    first=Path(__file__).with_name('three_cycle_saturated.json')
    old=json.loads(first.read_text())
    rows=list(json.loads(source.read_text())['full'].values())
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in old['order']),[])+r[97:] for r in rows]
    rng=np.random.default_rng(1919);plants=[]
    for p,q,w,H in old['survivors'][0][::171]:
        a,b=expand(p,q,w)
        head=[i for i in range(83) if H>>i&1]
        moves={h:rng.choice([z for z in (a,b) if not H>>z[h]&1],axis=0) for h in head}
        root=rng.permutation(83);sample=[]
        for r in rows:
            deck=root.copy();out=[]
            for h in rng.choice(head,len(r)):
                out.append(int(deck[h]));deck[moves[h]]=deck.copy()
            sample.append(out)
        assert run(prepare(sample),0,p,q,w,H)==-1
        plants.append(hashlib.sha256(bytes(root.tolist()+head+[int(tuple(moves[h])==a) for h in head]+list(a)+list(b))).hexdigest())
    survive=[];hist=[]
    for z,layouts in enumerate(old['survivors']):
        live=[];bad=[0]*83;data=prepare(rows if z<2 else ctrl)
        for case in layouts:
            c=run(data,z%2,*case)
            if c<0:live.append(case)
            else:bad[c]+=1
        survive.append(live);hist.append(bad)
        print(z,len(live),flush=True)
    file=Path(__file__)
    file.with_suffix('.json').write_text(json.dumps(dict(survivors=survive,rejections=hist,plants=plants,frame='Inherited exposed raw0/1 targets and controls; guard enforced only for observed emissions.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (file,first,source,file.with_name('three_cycle_saturated.py'))})))
if __name__=='__main__':main()
