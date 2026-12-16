"""Connected orbit requirements across four equal-input copies with nearby private labelings."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent


@njit
def root(parent,x):
    while x!=parent[x]:
        parent[x]=parent[parent[x]]
        x=parent[x]
    return x


@njit
def join(parent,weight,x,y):
    a=root(parent,x);b=root(parent,y)
    if a==b:return weight[a]
    if weight[a]<weight[b]:a,b=b,a
    parent[b]=a;weight[a]+=weight[b]
    return weight[a]


@njit
def change(label,a,b):
    if label==a:return b
    if label==b:return a
    return label


@njit
def measure(copies,a,b,c,d,skip,limit):
    parent=np.arange(83);weight=np.ones(83,np.int64);big=1
    for i in range(copies.shape[1]):
        first=-1
        for j in range(4):
            if j*copies.shape[1]+i==skip:continue
            v=copies[j,i]
            if j>=2:v=change(change(v,a,b),c,d)
            if first<0:first=v
            else:
                size=join(parent,weight,first,v)
                if size>limit:return size
                big=max(big,size)
    return big


@njit
def search(copies,swaps,depth,skip):
    best=84;witness=np.full(4,-1);count=0
    for i,(a,b) in enumerate(swaps):
        if depth==1:
            val=measure(copies,a,b,-1,-1,skip,best)
            if val<best:
                best=val;witness[:]=np.array([a,b,-1,-1]);count=0
            if val==best:count+=1
            continue
        for j in range(i+1,len(swaps)):
            c,d=swaps[j]
            # Disjoint transpositions commute. For a 3-cycle enumerate the
            # two orientations only once, using the two edges from its minimum.
            shared=a==c or a==d or b==c or b==d
            if shared and a!=c:continue
            for rev in range(1+int(shared)):
                x,y,z,t=(c,d,a,b) if rev else (a,b,c,d)
                val=measure(copies,x,y,z,t,skip,best)
                if val<best:
                    best=val;witness[:]=np.array([x,y,z,t]);count=0
                if val==best:count+=1
    return best,witness,count


def private(copies,skip=-1):
    groups=[]
    for i in range(copies.shape[1]):
        column={(j//2,int(r[i])) for j,r in enumerate(copies) if j*copies.shape[1]+i!=skip}
        for g in groups.copy():
            if column&g:column|=g;groups.remove(g)
        groups.append(column)
    widths=[max(sum(s==p for s,v in g) for p in (0,1)) for g in groups]
    assert sum(widths)<=83
    return max(widths),groups


def oracle(copies,seq):
    groups=[]
    for i in range(copies.shape[1]):
        group=set()
        for j,row in enumerate(copies):
            z=int(row[i])
            if j>=2:
                for a,b in seq:z=b if z==a else a if z==b else z
            group.add(z)
        for g in groups.copy():
            if group&g:group|=g;groups.remove(g)
        groups.append(group)
    return max(map(len,groups))


def main():
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    spans=[('W1',34),('W1',64),('E2',39),('E2',74)]
    copies=np.array([full[n][a:a+23] for n,a in spans])
    for row in copies:assert len(set(row))==18
    pairs=np.array(list(combinations(range(83),2)))
    rng=random.Random(1623);controls=[]
    for _ in range(12):
        # Exhaust distinct tiny permutations by ordinary swap products,
        # independently of the canonical disjoint-pair/3-cycle enumeration.
        arr=np.array([rng.choices(range(7),k=7) for _ in range(4)])
        small=list(combinations(range(7),2));seen={}
        for i in small:
            for j in small:
                if i==j:continue
                key=list(range(7))
                for a,b in (i,j):key[a],key[b]=key[b],key[a]
                seen[tuple(key)]=oracle(arr,[i,j])
        least=min(seen.values())
        v,_,count=search(arr,np.array(small),2,-1)
        assert v==least and count==sum(k==least for k in seen.values())
        controls.append(hashlib.sha256(arr.tobytes()).hexdigest())
    # Plant four reads per column from a shared small block, with a known
    # swap between initial labelings. The measured lower bound must survive.
    for _ in range(20):
        labels=rng.sample(range(83),83);swap=rng.sample(labels,2);arr=np.empty((4,23),np.int64)
        for i in range(23):
            block=rng.randrange(21)
            for j in range(4):
                z=rng.choice(labels[4*block:4*block+4])
                arr[j,i]=change(z,*swap) if j>=2 else z
        assert measure(arr,*swap,-1,-1,-1,83)<=4
        controls.append(hashlib.sha256(json.dumps([labels,swap,arr.tolist()]).encode()).hexdigest())
    results={}
    for depth in (1,2):
        v,s,c=search(copies,pairs,depth,-1);seq=s.tolist()
        assert oracle(copies,[seq[:2],seq[2:]])==v
        results[depth]=dict(minimum=int(v),example=seq,count=int(c))
    loose,_=private(copies)
    one_drop=[]
    for s in range(copies.size):
        v,sw,c=search(copies,pairs,1,s)
        one_drop.append(dict(drop=divmod(s,23),shared=int(measure(copies,-1,-1,-1,-1,s,83)),one_swap=int(v),witness=sw.tolist(),private=private(copies,s)[0]))
    shared=oracle(copies,[])
    print(shared,results,loose,[min(r[c] for r in one_drop) for c in ('shared','one_swap','private')])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(spans=spans,length=23,shared=shared,swaps=results,private=loose,drop=one_drop,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))

if __name__=='__main__':main()
