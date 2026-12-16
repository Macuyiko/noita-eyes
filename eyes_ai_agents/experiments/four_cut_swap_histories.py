"""Coincident card positions after two four-step class histories in a cut/swap deck."""
from pathlib import Path
import hashlib
import itertools
import json
import random
from collections import Counter
import numpy as np
from numba import njit
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
data=json.loads(src.read_bytes())["full"]
assert sum(map(len,data.values()))==1036
common=data["E1"][29:33]
assert common==data["W1"][29:33] and len(set(common))==4
@njit
def charts(b,d):
    arr=np.empty((16,83),np.int64)
    for word in range(16):
        slots=np.arange(83)
        for t in range(4):
            if word & (1<<t):
                slots=np.roll(slots,-b)
                slots[0],slots[d]=slots[d],slots[0]
            else:slots=np.roll(slots,-1)
        arr[word]=slots
    return arr

@njit
def census():
    hist=np.zeros((83,16,16,84),np.int32)
    for b in range(83):
        for d in range(1,42):
            a=charts(b,d)
            for x in range(16):
                for y in range(x):
                    f=np.sum(a[x]==a[y])
                    hist[b,x,y,f]+=1
    return hist

hist=census()
records=[]
for equal_cut in (False,True):
    for same_count in (False,True):
        h=sum((hist[1 if equal_cut else np.arange(83)!=1,x,y].reshape(-1,84).sum(axis=0)
                for x in range(16) for y in range(x) if (x.bit_count()==y.bit_count())==same_count),np.zeros(84,dtype=int))
        records.append(dict(equal_cut=equal_cut,same_count=same_count,hist={str(i):int(v) for i,v in enumerate(h) if v}))
        print(equal_cut,same_count,sum(h),sum(h[4:]),np.nonzero(h)[0][-1])
# Which normalized mechanisms can even accommodate unequal special counts?
details=[]
for b in range(83):
    if b==1:continue
    for d in range(1,42):
        a=charts(b,d)
        winners=[]
        for x in range(16):
            for y in range(x):
                if x.bit_count()!=y.bit_count():
                    f=int(np.sum(a[x]==a[y]))
                    if f>=4:winners.append([x,y,f])
        if winners:details.append([b,d,winners])
from collections import Counter
print("ratios",sorted(Counter(v[0] for v in details).items()),"configs",len(details))
island=data["E1"][37:50]
assert island==data["W1"][37:50]
print("second island distinct",len(set(island)))
# Every swap supplies one +d and one -d displacement across the whole deck.
# Compare the two paths of each initial card, reversing signs on the second.
# If f cards agree, all f require the same signed correction modulo 83.
def possible_count_difference(b,d,k):
    r=k*(b-1)*pow(d,-1,83)%83
    return len(set(island))*min(r,83-r)<=24-k
allowed=[[b,d,[k for k in range(1,9) if possible_count_difference(b,d,k)]]
         for b in range(83) if b!=1 for d in range(1,42)]
print("second island forces equal counts",sum(not ks for _,_,ks in allowed))
# Independent old-position to new-position physical implementation, arbitrary deck labels.
rng=random.Random(1689);controls=[]
for _ in range(64):
    b=rng.randrange(83);d=rng.randrange(1,42);x,y=rng.sample(range(16),2)
    deck=rng.sample(range(83),83)
    def forward(w):
        result=[None]*83
        for i,c in enumerate(deck):
            j=i
            for t in range(4):
                special=w>>t&1
                j=(j-(b if special else 1))%83
                if special and j in (0,d):j=d-j
            result[j]=c
        return result
    u,v=forward(x),forward(y)
    same=sum(a==c for a,c in zip(u,v))
    assert same==sum(charts(b,d)[x]==charts(b,d)[y])
    k=abs(x.bit_count()-y.bit_count())
    r=k*(b-1)*pow(d,-1,83)%83
    assert same*min(r,83-r)<=x.bit_count()+y.bit_count()
    controls.append(hashlib.sha256(repr((b,d,x,y,deck)).encode()).hexdigest())
out=dict(second_count_filter=allowed,unequal_count_survivors=details,second_island_distinct=len(set(island)),records=records,controls=controls,raw="shared entry E1/W1 at raw25, equal inputs raw[29,33), no assumption at raw[25,29). Distinct four ciphertext labels require four equal positions immediately before raw29; equal words always give 83.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
