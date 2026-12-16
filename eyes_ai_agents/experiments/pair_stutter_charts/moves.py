import importlib.util
import math
from pathlib import Path
import numpy as np
from numba import njit

spec=importlib.util.spec_from_file_location('frozen_pair_native',Path(__file__).resolve().parents[1]/'pair_matching_search/native.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)

@njit(nogil=True)
def valid(pos,ss,tt,q):
    for k in range(len(ss)):
        a=pos[ss[k]];b=pos[tt[k]]
        if a<0:
            if b>=0 or ss[k]!=tt[k]:return False
        elif b<0 or q[a]!=b:return False
    return True

@njit(nogil=True)
def energy(pos,src,dst,ops,n):
    weight,base=C.weights(pos,src,dst,ops,n);score=0;perms=np.empty((3,n),np.int64)
    for j in range(3):
        value,p=C.matching(weight[j]);score+=value;perms[j]=p
    return base-score,perms

@njit(nogil=True)
def block(pos,inverse,group,newslots,constrained):
    for j,s in enumerate(newslots):
        for k in range(j):
            if newslots[k]==s:return pos.copy(),False
        owner=inverse[s];inside=False
        for label in group:
            if owner==label:inside=True
        if not inside and constrained[owner]:return pos.copy(),False
    old=np.array([pos[x] for x in group],np.int64)
    freed=[];displaced=[]
    for s in old:
        if s not in newslots:freed.append(s)
    for s in newslots:
        if s not in old:displaced.append(inverse[s])
    assert len(freed)==len(displaced)
    out=pos.copy()
    for j,label in enumerate(group):out[label]=newslots[j]
    for j,label in enumerate(displaced):out[label]=freed[j]
    return out,True

@njit(nogil=True)
def proposal(pos,q,chain,path,constrained,ss,tt,src,dst,ops,perms,state,mode,n):
    count=n*(n-1)//2;inverse=np.empty(count,np.int64)
    for label in range(len(pos)):
        if pos[label]>=0:inverse[pos[label]]=label
    if mode>=90:
        for _ in range(16):
            state,s=C.random_int(state,count)
            if mode<95:
                group=chain;slots=np.array([s,q[s],q[q[s]]],np.int64);kind=2
            else:
                group=path;slots=np.array([s,q[s]],np.int64);kind=3
            if q[s]==s:continue
            out,ok=block(pos,inverse,group,slots,constrained)
            if ok and valid(out,ss,tt,q):return out,state,kind
    if mode<70:
        state,k=C.random_int(state,len(src));a=pos[src[k]];b=pos[dst[k]]
        if a>=0 and b>=0:
            left,right=C.pair_endpoints(n);u=perms[ops[k],left[a]];v=perms[ops[k],right[a]]
            if u>v:temp=u;u=v;v=temp
            slot=u*(2*n-u-1)//2+v-u-1
            if slot!=b:
                out=pos.copy();x=dst[k];y=inverse[slot];out[x],out[y]=out[y],out[x]
                if valid(out,ss,tt,q):return out,state,1
    for _ in range(16):
        state,a=C.random_int(state,len(pos));state,b=C.random_int(state,len(pos))
        if a==b or pos[a]<0 or pos[b]<0:continue
        out=pos.copy();out[a],out[b]=out[b],out[a]
        if valid(out,ss,tt,q):return out,state,0
    return pos.copy(),state,-1

@njit(nogil=True)
def anneal(src,dst,ops,ss,tt,q,chain,path,constrained,initial,proposals,state,temperature,n):
    pos=initial.copy();assert valid(pos,ss,tt,q)
    current,perms=energy(pos,src,dst,ops,n);best=current;bestpos=pos.copy();accepted=0;counts=np.zeros(5,np.int64)
    if best==0:return best,bestpos,state,0,accepted,counts
    decay=math.exp(math.log(.05/temperature)/max(1,proposals-1))
    for step in range(proposals):
        state,mode=C.random_int(state,100)
        out,state,kind=proposal(pos,q,chain,path,constrained,ss,tt,src,dst,ops,perms,state,mode,n)
        counts[kind+1]+=1;assert valid(out,ss,tt,q)
        if kind>=0:
            error,newperms=energy(out,src,dst,ops,n);delta=error-current
            state,draw=C.random_int(state,1000000000)
            if delta<=0 or draw/1000000000.<math.exp(-delta/temperature):
                pos=out;current=error;perms=newperms;accepted+=1
                if error<best:best=error;bestpos=pos.copy()
                if best==0:return best,bestpos,state,step+1,accepted,counts
        temperature*=decay
    return best,bestpos,state,proposals,accepted,counts
