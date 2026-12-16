import math
import numpy as np
from numba import njit
@njit
def score(C,W,q):
    n=len(q);value=0.
    for a in range(n):
        for b in range(n):
            if C[a,b]:value+=C[a,b]*W[(q[b]-q[a])%n]
    return value
@njit
def delta(C,W,q,a,b):
    n=len(q);pa,pb=q[a],q[b];value=0.
    for c in range(n):
        if c==a or c==b:continue
        pc=q[c]
        if C[a,c]:value+=C[a,c]*(W[(pc-pb)%n]-W[(pc-pa)%n])
        if C[c,a]:value+=C[c,a]*(W[(pb-pc)%n]-W[(pa-pc)%n])
        if C[b,c]:value+=C[b,c]*(W[(pc-pa)%n]-W[(pc-pb)%n])
        if C[c,b]:value+=C[c,b]*(W[(pa-pc)%n]-W[(pb-pc)%n])
    value+=(C[a,b]-C[b,a])*(W[(pa-pb)%n]-W[(pb-pa)%n])
    return value
@njit
def next32(s):
    s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff;return s&0xffffffff
@njit
def anneal(C,W,initial,state,steps,record=False):
    n=len(initial);q=initial.copy();inverse=np.empty(n,dtype=np.int64)
    for a in range(n):inverse[q[a]]=a
    total=score(C,W,q);best=total;key=q.copy();accepted=0
    ti=np.empty((steps if record else 0,4),dtype=np.int64);td=np.empty((steps if record else 0,3))
    for step in range(steps):
        state=next32(state);r1=state;state=next32(state);r2=state;state=next32(state);r3=state;state=next32(state);r4=state
        p1=r1%n;p2=(p1+(1 if r3&1 else -1))%n if r2%10<8 else (p1+1+r3%(n-1))%n;a,b=inverse[p1],inverse[p2];d=delta(C,W,q,a,b);temperature=5*math.exp(math.log(.05/5)*step/max(steps-1,1));take=d>=0 or (r4+.5)/4294967296<math.exp(d/temperature)
        if take:
            q[a],q[b]=q[b],q[a];inverse[p1],inverse[p2]=b,a;total+=d;accepted+=1
            if total>best:best=total;key=q.copy()
        if record:ti[step]=np.array([a,b,take,state]);td[step]=np.array([d,total,best])
    return q,key,total,best,state,accepted,ti,td
