import math
import numpy as np
from numba import njit
from experiments.polyphonic_viterbi.engine import decode

@njit
def valid(key,size):
    parent=np.arange(size);degree=np.zeros(size,dtype=np.int64)
    for c in range(83):
        a=key[2*c];b=key[2*c+1];degree[a]+=1;degree[b]+=1
        while parent[a]!=a:a=parent[a]
        while parent[b]!=b:b=parent[b]
        parent[a]=b
    component=-1
    for v in range(size):
        if degree[v]%2:return False
        if degree[v]>0:
            a=v
            while parent[a]!=a:a=parent[a]
            if component<0:component=a
            elif component!=a:return False
    return True

@njit
def anneal(raw,starts,quad,mono,probs,steps,seed,record):
    np.random.seed(seed);size=len(probs);cum=np.cumsum(probs)
    F=np.empty(83,dtype=np.int64)
    for i in range(83):F[i]=min(np.searchsorted(cum,np.random.random()),size-1)
    C=np.random.permutation(83);key=np.empty(166,dtype=np.int64)
    for i in range(83):key[2*C[i]]=F[i];key[2*C[i]+1]=F[i-1]
    assert valid(key,size)
    initial=key.copy();score,_,_=decode(raw,starts,key,quad,size,mono);initialscore=score
    best=score;bestkey=key.copy();stats=np.zeros(6,dtype=np.int64)
    count=steps if record else 0
    trialkeys=np.empty((count,166),dtype=np.int64);statekeys=np.empty((count,166),dtype=np.int64)
    scores=np.empty((count,4));draws=np.full(count,-1.);temps=np.empty(count)
    flags=np.zeros((count,3),dtype=np.int64);meta=np.empty((count,3),dtype=np.int64)
    for step in range(steps):
        kind=0 if np.random.random()<.5 else 1;stats[kind]+=1
        i=-1;j=-1;skip=False;before=score
        if kind==0:
            i=np.random.randint(166);j=np.random.randint(166)
            if key[i]==key[j]:skip=True
            else:
                a=key[i];key[i]=key[j];key[j]=a
        else:
            old=np.random.randint(size);new=np.random.randint(size)
            candidates=np.flatnonzero(key==old)
            if old==new or len(candidates)<2:skip=True
            else:
                x=np.random.randint(len(candidates));y=(x+1+np.random.randint(len(candidates)-1))%len(candidates)
                i=candidates[x];j=candidates[y];key[i]=new;key[j]=new
        temp=15*math.exp(math.log(.5/15)*step/max(steps-1,1));draw=-1.;ok=True;accepted=False;trial=np.nan
        if record:trialkeys[step]=key
        if skip:stats[2]+=1;trial=score
        else:
            ok=valid(key,size)
            if not ok:stats[3]+=1
            else:
                trial,_,_=decode(raw,starts,key,quad,size,mono);stats[4]+=1
                accepted=trial>=score
                if not accepted:draw=np.random.random();accepted=draw<math.exp((trial-score)/temp)
            if accepted:
                score=trial;stats[5]+=1
                if score>best:best=score;bestkey=key.copy()
            else:
                if kind==0:
                    a=key[i];key[i]=key[j];key[j]=a
                else:key[i]=old;key[j]=old
        if record:
            statekeys[step]=key;scores[step,0]=before;scores[step,1]=trial;scores[step,2]=score;scores[step,3]=best
            draws[step]=draw;temps[step]=temp;flags[step,0]=int(skip);flags[step,1]=int(ok);flags[step,2]=int(accepted)
            meta[step,0]=kind;meta[step,1]=i;meta[step,2]=j
    return best,bestkey,stats,initial,initialscore,trialkeys,statekeys,scores,draws,temps,flags,meta
