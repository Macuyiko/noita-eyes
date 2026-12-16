from clip_reset import *
import ctypes as ct,tempfile,time
from concurrent.futures import ThreadPoolExecutor
PTH=Path(__file__)
lib=ct.CDLL(str(Path(tempfile.gettempdir())/'clipwalk.dll'))
def problem(rows,edges):
    cells,vs,f,g=basis(rows,edges)
    labels=sorted({rows[k][i] for k,i in cells})
    # Solve the homogeneous equal-gap system for free translations.
    M=np.zeros((len(edges),83),dtype=int)
    for z,edge in enumerate(edges):
        for (k,i),sign in zip(edge[:2],[1,-1]):
            M[z,rows[k][i]]+=sign;M[z,rows[k][i-1]]-=sign
    F=np.eye(83,dtype=int);M%=83;l=0
    for i in labels:
        if not any(M[l:,i]):continue
        j=l+np.argmax(M[l:,i])
        M[[l,j]]=M[[j,l]];M[l]=M[l]*pow(int(M[l,i]),-1,83)%83
        a=M[:,i].copy();a[l]=0;M=(M-a[:,None]*M[l])%83
        F=(F-F[:,i,None]*M[l])%83;l+=1
    free=[j for j in labels if any(F[:,j])]
    cols=np.concatenate([f,F[:,free[:-1]]],axis=1)
    groups=components(edges)
    loc={v:i for i,G in enumerate(groups) for v in G}
    def state(u):
        a=np.zeros(cols.shape[1],int);a[vs.index(loc.get(u,u))]=1;return a
    heads=[]
    for G in groups:
        a=[(cols[rows[k][i]]-cols[rows[k][i-1]]+state((k,i-1)))%83 for k,i in G]
        assert all(np.array_equal(v,a[0]) for v in a)
        heads.append(a[0])
    mat=np.vstack([cols[labels],heads,[state(G[0]) for G in groups]])
    return labels,groups,vs,mat
def run(args,seed,restarts,steps,cap):
    labels,groups,vs,mat=args
    n=len(labels);ng=len(groups);nv=mat.shape[1]
    out=ct.create_string_buffer(cap*nv)
    stats=(ct.c_int*320)()
    assert n+2*ng<=320 and nv<=160
    t=lib.walk(ct.c_uint64(seed),n,ng,nv,len(vs),mat.T.astype(np.uint8).tobytes(),restarts,steps,cap,out,stats)
    return np.frombuffer(out.raw,dtype=np.uint8,count=t*nv).reshape(t,nv),np.array(stats)
if __name__=='__main__':
    args=problem(data,es)
    t=time.monotonic()
    with ThreadPoolExecutor(12) as pool:
        out=list(pool.map(lambda i:run(args,2137000+i,50,50000,50),range(12)))
    print(time.monotonic()-t,np.sum([s for x,s in out],axis=0)[:20])
    np.save(PTH.with_suffix('.npy'),np.vstack([x for x,s in out]))
