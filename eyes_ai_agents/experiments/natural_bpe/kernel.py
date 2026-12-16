import math
import numpy as np
from numba import njit

@njit
def value(key,factor,lp1,lp2,lp3,forbidden):
    a,b,c=factor;z=key[c]
    if b<0:return lp1[z],0
    y=key[b];bad=int(forbidden[y,z])
    if a<0:return lp2[y,z]-20*bad,bad
    return lp3[key[a],y,z]-20*bad,bad

@njit
def objective(key,factors,lp1,lp2,lp3,forbidden):
    total=0.;bad=0
    for factor in factors:
        s,n=value(key,factor,lp1,lp2,lp3,forbidden);total+=s;bad+=n
    return total,bad

@njit
def delta(key,a,b,factors,affected,sizes,cache,badcache,lp1,lp2,lp3,forbidden):
    # Independent of acceptance; caller restores or commits mutated key/caches.
    tmp=key[a];key[a]=key[b];key[b]=tmp
    touched=np.zeros(len(factors),np.bool_)
    for j in range(sizes[a]):touched[affected[a,j]]=True
    for j in range(sizes[b]):touched[affected[b,j]]=True
    ds=0.;db=0
    for i in range(len(factors)):
        if touched[i]:
            s,n=value(key,factors[i],lp1,lp2,lp3,forbidden);ds+=s-cache[i];db+=n-badcache[i]
    return ds,db,touched

@njit
def run(initial,factors,affected,sizes,lp1,lp2,lp3,forbidden,seed):
    np.random.seed(seed);key=initial.copy();cache=np.empty(len(factors));badcache=np.empty(len(factors),np.int64);total=0.;bad=0
    for i in range(len(factors)):
        cache[i],badcache[i]=value(key,factors[i],lp1,lp2,lp3,forbidden);total+=cache[i];bad+=badcache[i]
    initial_score=total;initial_bad=bad;found=bad==0;best=total if found else -np.inf;bestkey=key.copy()
    traces=np.empty((25,83),np.int64);scores=np.empty(25);violations=np.empty(25,np.int64);accepted=0;evaluated=0
    for step in range(250000):
        a=np.random.randint(83);b=np.random.randint(83)
        if a!=b:
            ds,db,touched=delta(key,a,b,factors,affected,sizes,cache,badcache,lp1,lp2,lp3,forbidden);candidate=total+ds;newbad=bad+db;evaluated+=1
            if newbad==0 and candidate>best:best=candidate;bestkey=key.copy();found=True
            temperature=15.*math.exp(math.log(.5/15.)*step/249999.)
            if ds>=0 or np.random.random()<math.exp(ds/temperature):
                total=candidate;bad=newbad;accepted+=1
                for i in range(len(factors)):
                    if touched[i]:cache[i],badcache[i]=value(key,factors[i],lp1,lp2,lp3,forbidden)
            else:
                tmp=key[a];key[a]=key[b];key[b]=tmp
        if (step+1)%10000==0:
            i=step//10000;traces[i]=key;scores[i]=total;violations[i]=bad
    return found,best,bestkey,key,total,bad,initial_score,initial_bad,traces,scores,violations,accepted,evaluated
