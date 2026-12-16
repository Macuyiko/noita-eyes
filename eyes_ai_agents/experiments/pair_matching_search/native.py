"""Exact Hungarian inner optimization and heuristic chart-only search."""
import math
import numpy as np
from numba import njit

@njit(nogil=True)
def random_int(state,bound):
    state=state*np.uint64(6364136223846793005)+np.uint64(1442695040888963407)
    return state,np.int64((state>>np.uint64(32))%np.uint64(bound))

@njit(nogil=True)
def matching(weight):
    # Integral shortest augmenting paths for minimum cost -weight.
    n=weight.shape[0];u=np.zeros(n+1,np.int64);v=np.zeros(n+1,np.int64)
    p=np.zeros(n+1,np.int64);way=np.zeros(n+1,np.int64)
    for row in range(1,n+1):
        p[0]=row;j0=0;minimum=np.full(n+1,10**9,np.int64);used=np.zeros(n+1,np.bool_)
        while True:
            used[j0]=True;i0=p[j0];delta=10**9;j1=0
            for j in range(1,n+1):
                if used[j]:continue
                current=-weight[i0-1,j-1]-u[i0]-v[j]
                if current<minimum[j]:minimum[j]=current;way[j]=j0
                if minimum[j]<delta:delta=minimum[j];j1=j
            for j in range(n+1):
                if used[j]:u[p[j]]+=delta;v[j]-=delta
                else:minimum[j]-=delta
            j0=j1
            if p[j0]==0:break
        while True:
            j1=way[j0];p[j0]=p[j1];j0=j1
            if j0==0:break
    permutation=np.empty(n,np.int64);score=0
    for j in range(1,n+1):permutation[p[j]-1]=j-1;score+=weight[p[j]-1,j-1]
    return score,permutation

@njit(nogil=True)
def pair_endpoints(n):
    count=n*(n-1)//2;left=np.empty(count,np.int64);right=np.empty(count,np.int64);at=0
    for a in range(n):
        for b in range(a+1,n):left[at]=a;right[at]=b;at+=1
    return left,right

@njit(nogil=True)
def contribution(weight,op,source,dest,positions,left,right,sign):
    a=positions[source];b=positions[dest]
    if a<0 or b<0:return
    weight[op,left[a],left[b]]+=sign;weight[op,left[a],right[b]]+=sign
    weight[op,right[a],left[b]]+=sign;weight[op,right[a],right[b]]+=sign

@njit(nogil=True)
def weights(positions,src,dst,ops,n):
    left,right=pair_endpoints(n);weight=np.zeros((4,n,n),np.int64);base=0
    for k in range(len(src)):
        base+=int(positions[src[k]]>=0)+int(positions[dst[k]]>=0)
        contribution(weight,ops[k],src[k],dst[k],positions,left,right,1)
    return weight,base

@njit(nogil=True)
def objective(positions,src,dst,ops,n):
    weight,base=weights(positions,src,dst,ops,n);permutations=np.empty((4,n),np.int64);score=0
    for j in range(4):
        value,p=matching(weight[j]);score+=value;permutations[j]=p
    return base-score,permutations

@njit(nogil=True)
def swap_update(positions,a,b,src,dst,ops,weight,left,right):
    affected=np.zeros(4,np.bool_)
    for k in range(len(src)):
        if src[k]==a or src[k]==b or dst[k]==a or dst[k]==b:
            contribution(weight,ops[k],src[k],dst[k],positions,left,right,-1);affected[ops[k]]=True
    temp=positions[a];positions[a]=positions[b];positions[b]=temp
    for k in range(len(src)):
        if src[k]==a or src[k]==b or dst[k]==a or dst[k]==b:
            contribution(weight,ops[k],src[k],dst[k],positions,left,right,1)
    return affected

@njit(nogil=True)
def anneal(src,dst,ops,auxiliary,n,total,proposals,state,temperature,initial,reuse):
    left,right=pair_endpoints(n);count=len(left)
    positions=np.full(total,-1,np.int64)
    if reuse:positions=initial.copy()
    else:
        state,index=random_int(state,len(auxiliary));aux=auxiliary[index]
        slots=np.arange(count,dtype=np.int64)
        for i in range(count-1,0,-1):
            state,j=random_int(state,i+1);temp=slots[i];slots[i]=slots[j];slots[j]=temp
        at=0
        for label in range(total):
            excluded=False
            for a in aux:
                if a==label:excluded=True;break
            if not excluded:positions[label]=slots[at];at+=1
        assert at==count
    labels=np.empty(count,np.int64);inverse=np.empty(count,np.int64);at=0
    for label in range(total):
        if positions[label]>=0:labels[at]=label;inverse[positions[label]]=label;at+=1
    weight,base=weights(positions,src,dst,ops,n);scores=np.empty(4,np.int64);perms=np.empty((4,n),np.int64)
    for j in range(4):scores[j],perms[j]=matching(weight[j])
    error=base-int(np.sum(scores));best=error;bestpos=positions.copy();accepted=0;guided=0
    if best==0:return best,bestpos,state,0,accepted,guided
    decay=math.exp(math.log(0.05/temperature)/max(1,proposals-1))
    for step in range(proposals):
        state,choice=random_int(state,100);a=-1;b=-1
        if choice<70:
            state,k=random_int(state,len(src));source=positions[src[k]];dest=positions[dst[k]]
            if source>=0 and dest>=0:
                u=perms[ops[k],left[source]];v=perms[ops[k],right[source]]
                if u>v:temp=u;u=v;v=temp
                desired=u*(2*n-u-1)//2+v-u-1
                if desired!=dest:a=dst[k];b=inverse[desired];guided+=1
        if a<0:
            state,i=random_int(state,count);state,j=random_int(state,count-1)
            if j>=i:j+=1
            a=labels[i];b=labels[j]
        olda=positions[a];oldb=positions[b]
        affected=swap_update(positions,a,b,src,dst,ops,weight,left,right)
        trial=scores.copy();trialperms=perms.copy()
        for op in range(4):
            if affected[op]:trial[op],trialperms[op]=matching(weight[op])
        newerror=base-int(np.sum(trial));delta=newerror-error
        state,draw=random_int(state,1000000000)
        take=delta<=0 or draw/1000000000.0<math.exp(-delta/temperature)
        if take:
            accepted+=1;scores=trial;perms=trialperms;error=newerror
            inverse[olda]=b;inverse[oldb]=a
            if error<best:best=error;bestpos=positions.copy()
            if best==0:return best,bestpos,state,step+1,accepted,guided
        else:swap_update(positions,a,b,src,dst,ops,weight,left,right)
        temperature*=decay
    return best,bestpos,state,proposals,accepted,guided
