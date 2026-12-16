import math
import numpy as np
from numba import njit

@njit
def decode(raw,starts,key,quad,size,mono):
    out=np.zeros(len(raw),dtype=np.int64)
    back=np.zeros((len(raw),8),dtype=np.int8)
    total=0.0
    for panel in range(len(starts)-1):
        a=starts[panel];b=starts[panel+1]
        if b-a<3:
            for t in range(a,b):out[t]=key[2*raw[t]]
            continue
        dp=np.zeros(8,dtype=np.float64)
        for t in range(a+3,b):
            nxt=np.full(8,-1e100,dtype=np.float64)
            for s in range(8):
                x=key[2*raw[t-3]+(s>>2)]
                y=key[2*raw[t-2]+((s>>1)&1)]
                z=key[2*raw[t-1]+(s&1)]
                prefix=(x*size+y)*size+z
                for choice in range(2):
                    ns=((s&3)<<1)|choice
                    value=dp[s]+quad[prefix*size+key[2*raw[t]+choice]]
                    if value>nxt[ns]:nxt[ns]=value;back[t,ns]=s
            dp=nxt
        state=0
        for s in range(1,8):
            if dp[s]>dp[state]:state=s
        total+=dp[state]
        for t in range(b-1,a+2,-1):
            out[t]=key[2*raw[t]+(state&1)]
            state=int(back[t,state])
        out[a]=key[2*raw[a]+(state>>2)]
        out[a+1]=key[2*raw[a+1]+((state>>1)&1)]
        out[a+2]=key[2*raw[a+2]+(state&1)]
    markov=total
    counts=np.zeros(size,dtype=np.int64)
    for ch in out:counts[ch]+=1
    for ch in range(size):total+=mono[ch,counts[ch]]
    return total,out,markov

@njit
def anneal(raw,starts,quad,mono,probs,steps,seed):
    np.random.seed(seed);size=len(probs);cum=np.cumsum(probs)
    key=np.empty(166,dtype=np.int64)
    for i in range(166):key[i]=min(np.searchsorted(cum,np.random.random()),size-1)
    score,_,_=decode(raw,starts,key,quad,size,mono)
    best=score;bestkey=key.copy();accepted=0
    for step in range(steps):
        i=np.random.randint(166);old=key[i];j=-1
        if np.random.random()<.8:new=np.random.randint(size)
        else:j=np.random.randint(166);new=key[j]
        if new==old:continue
        key[i]=new
        if j>=0:key[j]=old
        trial,_,_=decode(raw,starts,key,quad,size,mono)
        temp=15*math.exp(math.log(.5/15)*step/max(steps-1,1))
        if trial>=score or np.random.random()<math.exp((trial-score)/temp):
            score=trial;accepted+=1
            if score>best:best=score;bestkey=key.copy()
        else:
            key[i]=old
            if j>=0:key[j]=new
    return best,bestkey,accepted
