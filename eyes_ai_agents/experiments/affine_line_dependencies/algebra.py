"""Finite F9 linear algebra; coefficients encode a+b*i, i*i=2 over F3."""
import numpy as np
from numba import njit

ADD=np.array([[(a%3+b%3)%3+3*((a//3+b//3)%3) for b in range(9)] for a in range(9)],np.int64)
MUL=np.array([[((a%3)*(b%3)+2*(a//3)*(b//3))%3+3*(((a%3)*(b//3)+(a//3)*(b%3))%3) for b in range(9)] for a in range(9)],np.int64)
NEG=np.array([(-a%3)+3*(-(a//3)%3) for a in range(9)],np.int64)
INV=np.array([0]+[next(b for b in range(1,9) if MUL[a,b]==1) for a in range(1,9)],np.int64)

@njit
def rref(source):
    a=source.copy(); rows,cols=a.shape; rank=0
    for col in range(cols):
        p=-1
        for i in range(rank,rows):
            if a[i,col]: p=i; break
        if p<0: continue
        temp=a[rank].copy();a[rank]=a[p];a[p]=temp
        scale=INV[a[rank,col]]
        for j in range(cols): a[rank,j]=MUL[scale,a[rank,j]]
        for i in range(rows):
            if i==rank or a[i,col]==0: continue
            scale=NEG[a[i,col]]
            for j in range(cols): a[i,j]=ADD[a[i,j],MUL[scale,a[rank,j]]]
        rank+=1
        if rank==rows: break
    return a[:rank].copy()

@njit
def kernel(matrix):
    reduced=rref(matrix); n=matrix.shape[1]; pivots=np.empty(len(reduced),np.int64);used=np.zeros(n,np.bool_)
    for i in range(len(reduced)):
        for j in range(n):
            if reduced[i,j]:pivots[i]=j;used[j]=True;break
    out=np.zeros((n-len(reduced),n),np.int64);at=0
    for free in range(n):
        if used[free]:continue
        out[at,free]=1
        for i in range(len(reduced)):out[at,pivots[i]]=NEG[reduced[i,free]]
        at+=1
    return rref(out)

@njit
def intersection(basis,domain):
    n=basis.shape[1]; r=len(basis);outside=np.where(~domain)[0]
    matrix=np.empty((len(outside),r),np.int64)
    for j in range(len(outside)):
        for i in range(r):matrix[j,i]=basis[i,outside[j]]
    coeffs=kernel(matrix);out=np.zeros((len(coeffs),n),np.int64)
    for i in range(len(coeffs)):
        for j in range(r):
            for k in range(n):out[i,k]=ADD[out[i,k],MUL[coeffs[i,j],basis[j,k]]]
    return out

@njit
def collision(basis):
    n=basis.shape[1];signatures=np.eye(n,dtype=np.int64)
    for row in basis:
        p=0
        while row[p]==0:p+=1
        for j in range(n):signatures[p,j]=NEG[row[j]]
        signatures[p,p]=0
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
            relations=intersection(basis,mapping>=0); images=np.zeros_like(relations)
            for i in range(len(relations)):
                for j in range(len(mapping)):
                    if mapping[j]>=0:images[i,mapping[j]]=relations[i,j]
            basis=rref(np.concatenate((basis,images)));pair=collision(basis)
            if pair[0]>=0:
                history.append(len(basis));return basis,np.array(history),pair
        history.append(len(basis))
        if len(basis)==before:return basis,np.array(history),(-1,-1)
    raise AssertionError('finite rank growth')
