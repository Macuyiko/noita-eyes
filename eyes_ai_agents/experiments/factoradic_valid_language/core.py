"""Multi-label incremental score and exact totality-gated simulated annealing."""
import numpy as np
from numba import njit

@njit(cache=True)
def total(key,low,high,size):
    a=np.zeros(size,dtype=np.uint64);b=np.zeros(size,dtype=np.uint64);present=np.zeros(size,dtype=np.bool_)
    for c in range(60):
        v=key[c];a[v]|=low[c];b[v]|=high[c];present[v]=True
    for v in range(size):
        if present[v] and (a[v]!=np.uint64(18446744073709551615) or b[v]!=np.uint64(524287)):return False
    return True

@njit(cache=True)
def gram_value(row,key,quad,size):
    a=key[row[0]];b=key[row[1]];c=key[row[2]];d=key[row[3]]
    return quad[((a*size+b)*size+c)*size+d]

@njit(cache=True)
def trial(old,new,grams,ciphercounts,lettercounts,cache,quad,mono,affected,sizes,marks,stamp,indices,values,newcounts):
    size=len(lettercounts);number=0;delta=0.
    for v in range(size):newcounts[v]=lettercounts[v]
    for c in range(60):
        if old[c]==new[c]:continue
        newcounts[old[c]]-=ciphercounts[c];newcounts[new[c]]+=ciphercounts[c]
        for j in range(sizes[c]):
            g=affected[c,j]
            if marks[g]!=stamp:
                marks[g]=stamp;indices[number]=g;number+=1
    for j in range(number):
        g=indices[j];value=gram_value(grams[g],new,quad,size);values[j]=value;delta+=value-cache[g]
    for v in range(size):delta+=mono[v,newcounts[v]]-mono[v,lettercounts[v]]
    return delta,number

@njit(cache=True)
def anneal(grams,counts,affected,sizes,quad,mono,p,initial,low,high,proposals,seed):
    np.random.seed(seed);size=len(p);key=initial.copy();assert total(key,low,high,size)
    lettercounts=np.zeros(size,dtype=np.int64)
    for c in range(60):lettercounts[key[c]]+=counts[c]
    cache=np.empty(len(grams),dtype=np.float64)
    for g in range(len(grams)):cache[g]=gram_value(grams[g],key,quad,size)
    score=np.sum(cache)
    for v in range(size):score+=mono[v,lettercounts[v]]
    best=score;bestkey=key.copy();accepted=0;invalid=0
    marks=np.zeros(len(grams),dtype=np.int64);indices=np.empty(len(grams),dtype=np.int64);values=np.empty(len(grams));newcounts=np.empty(size,dtype=np.int64)
    cumulative=np.cumsum(p)
    for step in range(proposals):
        new=key.copy();move=np.random.randint(100);a=np.random.randint(60);b=np.random.randint(60)
        if move<35 or move>=95:
            u=np.random.random();v=0
            while v<size-1 and cumulative[v]<u:v+=1
            new[a]=v
            if move>=95:new[b]=v
        elif move<70:new[a]=key[b];new[b]=key[a]
        else:
            a=np.random.randint(size);b=np.random.randint(size)
            for c in range(60):
                if key[c]==a:new[c]=b
                elif key[c]==b:new[c]=a
        if move<70 or move>=95:
            if not total(new,low,high,size):invalid+=1;continue
        delta,number=trial(key,new,grams,counts,lettercounts,cache,quad,mono,affected,sizes,marks,step+1,indices,values,newcounts)
        temperature=15.*(.5/15.)**(step/max(proposals-1,1))
        if delta>=0 or np.random.random()<np.exp(delta/temperature):
            key=new;lettercounts[:]=newcounts;score+=delta;accepted+=1
            for j in range(number):cache[indices[j]]=values[j]
            if score>best:best=score;bestkey=key.copy()
    assert total(bestkey,low,high,size)
    return best,bestkey,accepted,invalid
