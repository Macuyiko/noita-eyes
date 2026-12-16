import numpy as np
def stationary(r):
    L=len(r);alphabet=sorted(set(r));P=np.zeros((L,L));H=np.zeros(83);moves=[]
    for i in range(L):
        row=[]
        for c in alphabet:
            d=next(d for d in range(1,L+1) if r[(i+d)%L]==c);assert d<=66;P[i,(i+d)%L]+=1/len(alphabet);row.append(d)
        moves.append(row)
    pi=np.full(L,1/L);converged=False
    for step in range(100000):
        update=pi@P
        if np.sum(abs(update-pi))<1e-14:pi=update;converged=True;break
        pi=update
    assert converged,'UNKNOWN_STATIONARY_ITERATION'
    for i,row in enumerate(moves):
        for d in row:H[d]+=pi[i]/len(alphabet)
    W=np.log((H+1e-6/83)/(1+1e-6))
    return dict(P=P,pi=pi,H=H,W=W,iterations=step+1,residual=float(np.sum(abs(pi@P-pi))))
def counts(rows,n=83):
    C=np.zeros((n,n),dtype=np.int64)
    for row in rows:
        for a,b in zip(row,row[1:]):C[a,b]+=1
    return C
def spectral(C,H):
    n=len(C);mass=C.sum(axis=1);M=(C+.01)/(mass[:,None]+.01*n);target=np.sum(H*np.exp(2j*np.pi*np.arange(n)/n))*np.mean(mass/(mass+.01*n));assert abs(target.imag)>1e-12
    values,vectors=np.linalg.eig(M);chosen=int(np.argmin(abs(values-target)));v=vectors[:,chosen];assert np.min(abs(v))>=1e-12
    order=np.argsort(np.angle(v),kind='stable');q=np.empty(n,dtype=np.int64);q[order]=np.arange(n)
    return q,dict(matrix=M.tolist(),theoretical_target=[float(target.real),float(target.imag)],eigenvalues=[[float(z.real),float(z.imag)] for z in values],chosen=chosen,vector=[[float(z.real),float(z.imag)] for z in v],residual=float(np.max(abs(M@v-values[chosen]*v))))
