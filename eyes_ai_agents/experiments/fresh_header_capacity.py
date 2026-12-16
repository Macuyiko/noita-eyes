"""Three arbitrary header permutations, free panel deal order and individual entry cuts."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from numba import njit,prange,set_num_threads
from seeded_three_class_stride import START,setup

HERE=Path(__file__).resolve().parent
WEEKS=(1569283200,1602720000)


@njit
def positions(seed):
    r=np.empty(344+82*12,np.int64);r[0]=seed
    for i in range(1,31):r[i]=16807*r[i-1]%2147483647
    r[31:34]=r[:3]
    for i in range(34,len(r)):r[i]=(r[i-31]+r[i-3])&0xffffffff
    pos=np.empty((12,83),np.int64);cursor=344
    for p in range(12):
        deck=np.arange(83)
        for h in range(82,0,-1):
            j=(r[cursor]>>1)%(h+1);cursor+=1
            tmp=deck[h];deck[h]=deck[j];deck[j]=tmp
        for h in range(83):pos[p,deck[h]]=h
    return pos


@njit
def top3(pos,labels):
    # Equal signatures iff rotations can match all these slots at entry.
    sig=np.zeros(9,np.int64);result=np.zeros(len(labels),np.int64)
    for i,c in enumerate(labels):
        for p in range(9):sig[p]=83*sig[p]+(pos[p,c]-pos[p,labels[0]])%83
        counts=np.zeros(9,np.int64)
        for a in range(9):
            b=0
            while sig[b]!=sig[a]:b+=1
            counts[b]+=1
        result[i]=np.sort(counts)[-3:].sum()
    return result


@njit(parallel=True)
def week(start,size,labels):
    results=np.empty((size,2,len(labels)),np.uint8)
    for i in prange(size):
        p=positions(start+i)
        results[i,0]=top3(p[:9],labels);results[i,1]=top3(p[3:],labels)
    return results


def forests():
    out=[]
    for chosen in combinations(range(9),6):
        def partition(idx,banks):
            if idx==6:
                if len(banks)==3:
                    out.append([[b[0],p] for b in banks for p in b[1:]])
                return
            for b in banks:
                b.append(chosen[idx]);partition(idx+1,banks);b.pop()
            if len(banks)<3:partition(idx+1,banks+[[chosen[idx]]])
        partition(0,[])
    return np.array(out)


@njit
def unknown(pos,trees):
    diff=np.zeros((9,9,83),np.int64)
    for a in range(9):
        for b in range(a+1,9):
            for h in range(83):diff[a,b,h]=(pos[a,h]-pos[b,h])%83
    hist=np.zeros(83**3,np.int64);codes=np.empty(83,np.int64)
    best=0;which=-1;winner=0
    for i in range(len(trees)):
        e=trees[i]
        for h in range(83):
            k=(diff[e[0,0],e[0,1],h]*83+diff[e[1,0],e[1,1],h])*83+diff[e[2,0],e[2,1],h]
            codes[h]=k;hist[k]+=1
            if hist[k]>best:best=hist[k];which=i;winner=k
        for k in codes:hist[k]=0
    return best,which,winner


def main():
    set_num_threads(8)
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    labels=np.array([66,5,49,75,54])
    group=[n for n,row in data.items() if row[1:6]==labels.tolist()]
    assert len(group)==6
    trees=forests();assert len(trees)==7560
    for s in (1,START,START+63):
        assert np.array_equal(positions(s),np.argsort(setup(s),axis=1))
    # Plant three pairs with private rotations, and check all 7560 partitions directly.
    rng=random.Random(1664);p=np.array([rng.sample(range(83),83) for _ in range(9)])
    for a,b in [(0,2),(4,7),(1,8)]:p[b]=(p[a]+rng.randrange(83))%83
    assert top3(p,labels)[-1]>=6 and unknown(p,trees)[0]==83
    q=positions(START)[:9]
    brute=0
    for e in trees:
        tuples=zip(*[((q[a]-q[b])%83).tolist() for a,b in e])
        brute=max(brute,max(Counter(tuples).values()))
    assert brute==unknown(q,trees)[0]
    hist={};examples={}
    for start in WEEKS:
        result=week(start,604800,labels)
        for mode in range(2):
            for i in range(5):
                key=f'{start}.{mode}.{i+1}'
                hist[key]=np.bincount(result[:,mode,i],minlength=10).tolist()
                pick=np.flatnonzero(result[:,mode,i]>=6)
                examples[key]=[start+int(x) for x in pick[:5]]
    arbitrary=[]
    for seed in range(START,START+64):
        p=positions(seed)
        for mode,deck in enumerate((p[:9],p[3:])):
            best,idx,code=unknown(deck,trees)
            e=trees[idx];sign=tuple((code//(83**v))%83 for v in (2,1,0))
            cards=[c for c in range(83) if tuple((deck[a,c]-deck[b,c])%83 for a,b in e)==sign]
            assert len(cards)==best
            arbitrary.append(dict(seed=seed,mode=mode,best=best,edges=e.tolist(),cards=cards))
    files=[source,Path(__file__),HERE/'seeded_three_class_stride.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(hist=hist,examples=examples,arbitrary=arbitrary,group=group,
        coords='raw1:6 six literal openings, one raw0 header move; all target data previously exposed; modes first nine or fourth through twelfth FY decks',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
    for i in range(1,6):print(i,[sum(hist[f'{s}.{m}.{i}'][6:]) for s in WEEKS for m in range(2)])
    print(Counter(r['best'] for r in arbitrary))


if __name__=='__main__':main()
