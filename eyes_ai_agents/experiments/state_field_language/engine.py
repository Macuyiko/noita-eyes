import math
import numpy as np
from numba import njit
@njit
def score(key,grams,counts,quad,mono):
    A=mono.shape[0];hist=np.zeros(A,np.int64);value=0.0
    for v in range(len(key)):hist[key[v]]+=counts[v]
    for g in grams:value+=quad[((key[g[0]]*A+key[g[1]])*A+key[g[2]])*A+key[g[3]]]
    for c in range(A):value+=mono[c,hist[c]]
    return value
@njit
def anneal(initial,grams,counts,quad,mono,steps,seed,trace=False):
    np.random.seed(seed);A=mono.shape[0];key=initial.copy();current=score(key,grams,counts,quad,mono);best=current;bestkey=key.copy();attempts=np.zeros(3,np.int64);outcomes=np.zeros(3,np.int64);T=np.empty((steps if trace else 0,len(key)),np.int64);S=T.copy();flags=np.empty((steps if trace else 0,2),np.int64);values=np.empty((steps if trace else 0,4),np.float64)
    for step in range(steps):
        u=np.random.random();kind=0 if u<.6 else (1 if u<.8 else 2);attempts[kind]+=1;trial=key.copy()
        if kind<2:
            a=np.random.randint(len(key));old=key[a]
            if kind==0:new=np.random.randint(A);trial[a]=new
            else:b=(a+1+np.random.randint(len(key)-1))%len(key);new=key[b];trial[a]=new;trial[b]=old
            noop=old==new
        else:
            old=np.random.randint(A);new=(old+1+np.random.randint(A-1))%A;changed=False
            for v in range(len(key)):
                if key[v]==old:trial[v]=new;changed=True
                elif key[v]==new:trial[v]=old;changed=True
            noop=not changed
        temp=15*math.exp(math.log(.5/15)*step/max(steps-1,1));value=math.nan;delta=math.nan;accept_u=-1.0
        if noop:outcome=0
        else:
            value=score(trial,grams,counts,quad,mono);delta=value-current
            if delta<0:accept_u=np.random.random()
            if delta>=0 or accept_u<math.exp(delta/temp):
                outcome=2;key=trial.copy();current=value
                if current>best:best=current;bestkey=key.copy()
            else:outcome=1
        outcomes[outcome]+=1
        if trace:T[step]=trial;S[step]=key;flags[step,0]=kind;flags[step,1]=outcome;values[step,0]=temp;values[step,1]=value;values[step,2]=accept_u;values[step,3]=delta
    return best,bestkey,current,key,attempts,outcomes,T,S,flags,values
