import numpy as np
from numba import njit

@njit
def rref(source):
    a=source.copy()%3;rows,cols=a.shape;rank=0
    for col in range(cols):
        pivot=-1
        for i in range(rank,rows):
            if a[i,col]:pivot=i;break
        if pivot<0:continue
        tmp=a[rank].copy();a[rank]=a[pivot];a[pivot]=tmp
        if a[rank,col]==2:a[rank]=(2*a[rank])%3
        for i in range(rows):
            if i!=rank and a[i,col]:a[i]=(a[i]-a[i,col]*a[rank])%3
        rank+=1
        if rank==rows:break
    return a[:rank].copy()

@njit
def intersection(basis,domain):
    n=basis.shape[1];r=len(basis);outside=np.where(~domain)[0]
    m=np.empty((len(outside),r),np.int64)
    for j in range(len(outside)):
        for i in range(r):m[j,i]=basis[i,outside[j]]
    reduced=rref(m);pivots=np.empty(len(reduced),np.int64);used=np.zeros(r,np.bool_)
    for i in range(len(reduced)):
        for j in range(r):
            if reduced[i,j]:pivots[i]=j;used[j]=True;break
    out=np.zeros((r-len(reduced),n),np.int64);at=0
    for free in range(r):
        if used[free]:continue
        coeff=np.zeros(r,np.int64);coeff[free]=1
        for j in range(len(reduced)):coeff[pivots[j]]=(-reduced[j,free])%3
        for j in range(r):out[at]=(out[at]+coeff[j]*basis[j])%3
        at+=1
    return out

@njit
def collision(basis):
    n=basis.shape[1];signatures=np.eye(n,dtype=np.int64)
    for row in basis:
        p=0
        while row[p]==0:p+=1
        signatures[p]=(-row)%3;signatures[p,p]=0
    for i in range(n):
        for j in range(i+1,n):
            equal=True
            for k in range(n):
                if signatures[i,k]!=signatures[j,k]:equal=False;break
            if equal:return i,j
    return -1,-1

@njit
def closure(initial,maps):
    basis=rref(initial);history=[len(basis)];pair=collision(basis)
    if pair[0]>=0:return basis,np.array(history),pair
    for _ in range(basis.shape[1]+1):
        before=len(basis)
        for mapping in maps:
            relations=intersection(basis,mapping>=0)
            images=np.zeros_like(relations)
            for i in range(len(relations)):
                for j in range(len(mapping)):
                    if mapping[j]>=0:images[i,mapping[j]]=relations[i,j]
            basis=rref(np.concatenate((basis,images)))
            pair=collision(basis)
            if pair[0]>=0:
                history.append(len(basis));return basis,np.array(history),pair
        history.append(len(basis))
        if len(basis)==before:return basis,np.array(history),(-1,-1)
    raise AssertionError('finite rank growth failed')
