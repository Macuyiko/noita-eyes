import math
import numpy as np
from numba import njit
@njit
def score(F,u,grams,counts,quad,mono):
    A=mono.shape[0];hist=np.zeros(A,np.int64);value=0.0
    for v in range(len(F)):hist[F[v]]+=counts[u,v]
    for g in grams[u]:value+=quad[((F[g[0]]*A+F[g[1]])*A+F[g[2]])*A+F[g[3]]]
    for c in range(A):value+=mono[c,hist[c]]
    return value
@njit
def anneal(initial,u0,grams,counts,quad,mono,steps,seed,trace=False):
    np.random.seed(seed);A=mono.shape[0];N=len(initial);F=initial.copy();u=u0;current=score(F,u,grams,counts,quad,mono);best=current;bestF=F.copy();bestu=u;attempts=np.zeros(4,np.int64);outcomes=np.zeros(3,np.int64);T=np.empty((steps if trace else 0,N),np.int64);S=T.copy();heads=np.empty((steps if trace else 0,2),np.int64);flags=np.empty((steps if trace else 0,2),np.int64);values=np.empty((steps if trace else 0,4),np.float64)
    for step in range(steps):
        z=np.random.random();kind=0 if z<.5 else (1 if z<.7 else (2 if z<.9 else 3));attempts[kind]+=1;trial=F.copy();tu=u
        if kind<2:
            a=np.random.randint(N);old=F[a]
            if kind==0:new=np.random.randint(A);trial[a]=new
            else:b=(a+1+np.random.randint(N-1))%N;new=F[b];trial[a]=new;trial[b]=old
            noop=old==new
        elif kind==2:
            old=np.random.randint(A);new=(old+1+np.random.randint(A-1))%A;changed=False
            for v in range(N):
                if F[v]==old:trial[v]=new;changed=True
                elif F[v]==new:trial[v]=old;changed=True
            noop=not changed
        else:tu=(u+1+np.random.randint(N-1))%N;trial[u]=np.random.randint(A);noop=False
        temp=15*math.exp(math.log(.5/15)*step/max(steps-1,1));value=math.nan;delta=math.nan;au=-1.0
        if noop:outcome=0
        else:
            value=score(trial,tu,grams,counts,quad,mono);delta=value-current
            if delta<0:au=np.random.random()
            if delta>=0 or au<math.exp(delta/temp):
                outcome=2;F=trial.copy();u=tu;current=value
                if current>best:best=current;bestF=F.copy();bestu=u
            else:outcome=1
        outcomes[outcome]+=1
        if trace:T[step]=trial;S[step]=F;heads[step,0]=tu;heads[step,1]=u;flags[step,0]=kind;flags[step,1]=outcome;values[step,0]=temp;values[step,1]=value;values[step,2]=au;values[step,3]=delta
    return best,bestF,bestu,current,F,u,attempts,outcomes,T,S,heads,flags,values
