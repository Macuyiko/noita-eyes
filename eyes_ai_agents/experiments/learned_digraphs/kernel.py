import math
import numpy as np
from numba import njit
@njit
def value(key,gram,quad,size):
    return quad[((key[gram[0]]*size+key[gram[1]])*size+key[gram[2]])*size+key[gram[3]]]
@njit
def change(key,indices,new,count,glyph_counts,char_counts,grams,affected,sizes,quad,mono,scores,marks,stamp,touched,trial,dc):
    dc[:]=0
    for k in range(count):
        i=indices[k];dc[key[i]]-=glyph_counts[i];dc[new[k]]+=glyph_counts[i];key[i]=new[k]
    length=0;delta=0.
    for c in range(len(dc)):
        if dc[c]:delta+=mono[c,char_counts[c]+dc[c]]-mono[c,char_counts[c]]
    for k in range(count):
        for j in range(sizes[indices[k]]):
            at=affected[indices[k],j]
            if marks[at]!=stamp:marks[at]=stamp;touched[length]=at;length+=1
    for k in range(length):
        at=touched[k];trial[k]=value(key,grams[at],quad,len(dc));delta+=trial[k]-scores[at]
    return delta,length
@njit
def anneal(grams,glyph_counts,affected,sizes,quad,mono,weights,steps,seed):
    np.random.seed(seed);size=mono.shape[0];key=np.zeros(166,np.int64);owners=np.full(size*size,-1,np.int64);cumulative=np.cumsum(weights);char_counts=np.zeros(size,np.int64)
    for label in range(83):
        while True:
            pair=min(np.searchsorted(cumulative,np.random.random()),size*size-1)
            if owners[pair]<0:break
        owners[pair]=label;key[2*label]=pair//size;key[2*label+1]=pair%size
    for i in range(166):char_counts[key[i]]+=glyph_counts[i]
    scores=np.array([value(key,g,quad,size) for g in grams]);total=np.sum(scores)
    for c in range(size):total+=mono[c,char_counts[c]]
    best=total;bestkey=key.copy();marks=np.zeros(len(grams),np.int64);touched=np.empty(len(grams),np.int64);trial=np.empty(len(grams));dc=np.zeros(size,np.int64);indices=np.empty(4,np.int64);new=np.empty(4,np.int64);old=np.empty(4,np.int64);accepted=0;invalid=0
    for step in range(steps):
        first=np.random.randint(83);second=-1;oldpair=key[2*first]*size+key[2*first+1]
        if np.random.random()<.8:
            count=1;indices[0]=2*first+np.random.randint(2);new[0]=np.random.randint(size)
            if new[0]==key[indices[0]]:continue
            newpair=(new[0]*size+key[2*first+1]) if indices[0]%2==0 else (key[2*first]*size+new[0])
            if owners[newpair]>=0 and owners[newpair]!=first:invalid+=1;continue
        else:
            second=np.random.randint(83)
            if first==second:continue
            count=4;indices[:]=np.array([2*first,2*first+1,2*second,2*second+1]);new[:]=np.array([key[2*second],key[2*second+1],key[2*first],key[2*first+1]])
            newpair=key[2*second]*size+key[2*second+1]
        for k in range(count):old[k]=key[indices[k]]
        delta,length=change(key,indices,new,count,glyph_counts,char_counts,grams,affected,sizes,quad,mono,scores,marks,step+1,touched,trial,dc)
        temperature=15.*math.exp(math.log(.5/15.)*step/max(steps-1,1))
        if delta>=0 or np.random.random()<math.exp(delta/temperature):
            accepted+=1;char_counts+=dc
            for k in range(length):scores[touched[k]]=trial[k]
            owners[oldpair]=-1
            if second>=0:owners[newpair]=-1
            owners[newpair]=first
            if second>=0:owners[oldpair]=second
            total+=delta
            if total>best:best=total;bestkey=key.copy()
        else:
            for k in range(count):key[indices[k]]=old[k]
    return best,bestkey,accepted,invalid
