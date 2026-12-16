import math
import numpy as np
from numba import njit

@njit
def gram_value(key, gram, table):
    address=0
    for x in gram: address=address*27+key[x]
    return float(table[address])

@njit
def setup(key, grams, counts, table, entropy):
    letters=np.zeros(27,np.int64)
    for v in range(len(key)): letters[key[v]]+=counts[v]
    cache=np.empty(len(grams)); total=0.
    for i in range(len(grams)):
        cache[i]=gram_value(key,grams[i],table); total+=cache[i]
    h=0.
    for c in letters: h+=entropy[c]
    return letters,cache,total,h

@njit
def trial(key, v, new, counts, letters, grams, affected, sizes, cache, table, entropy, total, h):
    old=key[v]; mass=counts[v]
    if new==old: return total,h
    newh=h-entropy[letters[old]]-entropy[letters[new]]+entropy[letters[old]-mass]+entropy[letters[new]+mass]
    key[v]=new; out=total
    for j in range(sizes[v]):
        i=affected[v,j];out+=gram_value(key,grams[i],table)-cache[i]
    key[v]=old
    return out,newh

@njit
def run(grams,counts,affected,sizes,table,entropy,probabilities,seed):
    np.random.seed(seed);cdf=np.cumsum(probabilities);key=np.empty(166,np.int64)
    for i in range(166): key[i]=min(np.searchsorted(cdf,np.random.random()),26)
    initial=key.copy();letters,cache,total,h=setup(key,grams,counts,table,entropy)
    initial_score=total/len(grams)*h;best=initial_score;bestkey=key.copy()
    traces=np.empty((32,166),np.int64);scores=np.empty(32);evaluations=0
    for sweep in range(32):
        temperature=2.*math.exp(math.log(.02/2.)*sweep/31.)
        for v in np.random.permutation(166):
            candidates=np.empty(27); sums=np.empty(27); hs=np.empty(27)
            old=key[v]
            for c in range(27):
                sums[c],hs[c]=trial(key,v,c,counts,letters,grams,affected,sizes,cache,table,entropy,total,h)
                value=sums[c]/len(grams)*hs[c];candidates[c]=value;evaluations+=1
                if value>best:
                    best=value;bestkey=key.copy();bestkey[v]=c
            peak=np.max(candidates);weights=np.exp((candidates-peak)/temperature)
            draw=np.random.random()*np.sum(weights);accum=0.;chosen=26
            for c in range(27):
                accum+=weights[c]
                if draw<accum:chosen=c;break
            key[v]=chosen;letters[old]-=counts[v];letters[chosen]+=counts[v]
            total=sums[chosen];h=hs[chosen]
            for j in range(sizes[v]):
                i=affected[v,j];cache[i]=gram_value(key,grams[i],table)
        traces[sweep]=key;scores[sweep]=total/len(grams)*h
    return best,bestkey,initial,initial_score,key,total/len(grams)*h,traces,scores,evaluations
