import math
import numpy as np
from numba import njit

@njit
def pool_valid(key,letter,raw,starts,lengths):
    L=0
    for v in key:
        if v==letter:L+=1
    if L==0:return True
    for m in range(len(starts)):
        allowed=np.ones(L,np.bool_);alive=L;last=np.full(len(key),-1,np.int64);i=0
        for pos in range(starts[m],starts[m]+lengths[m]):
            v=raw[pos]
            if key[v]!=letter:continue
            before=last[v]
            if before>=0 and i-before<L:
                for t in range(L):
                    if allowed[t] and (before-t)//L==(i-t)//L:allowed[t]=False;alive-=1
                if alive==0:return False
            last[v]=i;i+=1
    return True

@njit
def score(key,grams,counts,quad,mono):
    size=mono.shape[0];hist=np.zeros(size,np.int64);total=0.0
    for v in range(len(key)):hist[key[v]]+=counts[v]
    for g in grams:total+=quad[((key[g[0]]*size+key[g[1]])*size+key[g[2]])*size+key[g[3]]]
    for c in range(size):total+=mono[c,hist[c]]
    return total

@njit
def anneal(initial,raw,starts,lengths,grams,counts,quad,mono,steps,seed,trace=False):
    np.random.seed(seed);size=mono.shape[0];key=initial.copy();current=score(key,grams,counts,quad,mono);best=current;bestkey=key.copy();attempts=np.zeros(3,np.int64);outcomes=np.zeros(4,np.int64)
    trace_trials=np.empty((steps if trace else 0,len(key)),np.int64);trace_states=np.empty((steps if trace else 0,len(key)),np.int64);trace_flags=np.empty((steps if trace else 0,2),np.int64);trace_values=np.empty((steps if trace else 0,4),np.float64)
    for step in range(steps):
        u=np.random.random();kind=0 if u<0.6 else (1 if u<0.8 else 2);attempts[kind]+=1;trial=key.copy();noop=False;old=-1;new=-1
        if kind<2:
            a=np.random.randint(len(key));old=key[a]
            if kind==0:new=np.random.randint(size);trial[a]=new
            else:b=(a+1+np.random.randint(len(key)-1))%len(key);new=key[b];trial[a]=new;trial[b]=old
            noop=old==new
        else:
            old=np.random.randint(size);new=(old+1+np.random.randint(size-1))%size;changed=False
            for v in range(len(key)):
                if key[v]==old:trial[v]=new;changed=True
                elif key[v]==new:trial[v]=old;changed=True
            noop=not changed
        temp=15.0*math.exp(math.log(0.5/15.0)*step/max(steps-1,1));value=math.nan;delta=math.nan;accept_u=-1.0
        if noop:outcome=0
        elif kind<2 and (not pool_valid(trial,new,raw,starts,lengths) or (kind==1 and not pool_valid(trial,old,raw,starts,lengths))):outcome=1
        else:
            value=score(trial,grams,counts,quad,mono);delta=value-current
            if delta<0:accept_u=np.random.random()
            if delta>=0 or accept_u<math.exp(delta/temp):
                outcome=3;key=trial.copy();current=value
                if current>best:best=current;bestkey=key.copy()
            else:outcome=2
        outcomes[outcome]+=1
        if trace:
            trace_trials[step]=trial;trace_states[step]=key;trace_flags[step,0]=kind;trace_flags[step,1]=outcome;trace_values[step,0]=temp;trace_values[step,1]=value;trace_values[step,2]=accept_u;trace_values[step,3]=delta
    return best,bestkey,current,key,attempts,outcomes,trace_trials,trace_states,trace_flags,trace_values
