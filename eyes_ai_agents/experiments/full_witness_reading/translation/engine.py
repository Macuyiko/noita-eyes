import math
import numpy as np
from numba import njit
from experiments.homophonic_language.run import trial_delta,gram_score

@njit
def anneal(grams,counts,affected,sizes,quad,mono,alphabet_size,steps,seed):
    np.random.seed(seed);key=np.random.permutation(alphabet_size)[:26].copy();letters=np.zeros(alphabet_size,dtype=np.int64)
    for c in range(26):letters[key[c]]+=counts[c]
    scores=np.empty(len(grams));total=0.
    for j in range(len(grams)):scores[j]=gram_score(key,grams[j],quad,alphabet_size);total+=scores[j]
    for c in range(alphabet_size):total+=mono[c,letters[c]]
    best=total;bestkey=key.copy();accepted=0
    marks=np.zeros(len(grams),dtype=np.int64);touched=np.empty(len(grams),dtype=np.int64);trials=np.empty(len(grams))
    for step in range(steps):
        first=np.random.randint(26);old=key[first];new=np.random.randint(alphabet_size)
        if old==new:continue
        second=-1
        for c in range(26):
            if key[c]==new:second=c;break
        delta,n,mass=trial_delta(key,first,second,new,counts,letters,grams,affected,sizes,quad,mono,alphabet_size,scores,marks,step+1,touched,trials)
        temp=15*math.exp(math.log(.5/15)*step/max(steps-1,1))
        if delta>=0 or np.random.random()<math.exp(delta/temp):
            accepted+=1;letters[old]-=mass;letters[new]+=mass
            for j in range(n):scores[touched[j]]=trials[j]
            total+=delta
            if total>best:best=total;bestkey=key.copy()
        else:
            key[first]=old
            if second>=0:key[second]=new
    return best,bestkey,accepted
