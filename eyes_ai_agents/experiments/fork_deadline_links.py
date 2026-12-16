from fork_deadline_cost import *
import numpy as np,ctypes as ct,threading,tempfile
from itertools import product
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__)
keys=['E4','W4','E5'];R=list(range(83));H=set(range(0,83,2))
def domains(rows,k,t,h):
    z=np.ones((2,83,83),dtype=np.uint8)
    for i,c in enumerate(rows[k][1:],1):
        a=int(i>t);shift=i-(t+1 if a else 1)
        slots={0} if i==t else h-{0}
        z[a,c]&=np.array([(j-shift)%83 in slots for j in R],dtype=np.uint8)
        if not z[a,c].any():return None
    return z
def replay(rows,times,h,root,p):
    assert sorted(root)==sorted(p)==R and p.index(0) not in h
    used=set();hh={}
    for k,t in zip(keys,times):
        z=root
        for i,c in enumerate(rows[k][1:],1):
            a=z.index(c);assert a in h and (a==0)==(i==t)
            hh[k,i]=a;used.add(a);z=z[1:]+z[:1] if a else [z[j] for j in p]
    assert all(hh[a]==hh[b] for a,b in setup(data)[0].values() if a[0]=="E4")
    return sorted(used)
def physical(rows,times,h,dd,cap):
    d=np.ones((5,83,83),dtype=np.uint8)
    for j,z in enumerate(dd,1):
        d[0]&=z[0];d[j]=z[1]
    d[4,sorted(h),0]=0
    if not d.any(axis=2).all():return 0,0,None
    hint=np.full((5,83),-1,dtype=np.int32)
    edges=np.array([[0,i,(t-1)%83] for i,t in enumerate(times,1)],dtype=np.int32)
    ans=np.zeros(417,dtype=np.int32)
    fun=ct.CDLL(str(Path(tempfile.gettempdir())/'eyes2118.dll')).solve
    ptr=lambda v:ct.c_void_p(v.ctypes.data)
    def loc(k,i):
        j=keys.index(k);t=times[j]
        return (j+1 if i>t else 0,rows[k][i],i-(t+1 if i>t else 1))
    ll=[]
    for a,b in setup(data)[0].values():
        if a[0]!='E4':continue
        u,c,i=loc(*a);v,y,j=loc(*b)
        ll.append([u,c,v,y,(j-i)%83])
    assert len(ll)==13
    links=np.array(ll,dtype=np.int32)
    ok=fun(ptr(d),ptr(edges),4,ptr(hint),cap,ptr(ans),ptr(links))
    if ok!=1:return ok,int(ans[0]),None
    root=np.argsort(ans[2:85]).tolist();p=ans[-83:].tolist()
    used=replay(rows,times,h,root,p)
    return 1,int(ans[0]),dict(root=root,perm=p,used=used,times=times,hash=hashlib.sha256(json.dumps([root,p]).encode()).hexdigest())
def main():
    rng=random.Random(2117)
    times=[38,55,24]
    plant={}
    root=rng.sample(R,83);p=rng.sample(R,83)
    while p.index(0) in H:rng.shuffle(p)
    tied={b:a for a,b in setup(data)[0].values() if a[0]=='E4'}
    drawn={}
    for k,t in zip(keys,times):
        z=root;plant[k]=[-1]
        for i in range(1,len(data[k])):
            a=0 if i==t else rng.randrange(1,42)*2
            if (k,i) in tied:a=drawn[tied[k,i]]
            drawn[k,i]=a
            plant[k].append(z[a]);z=z[1:]+z[:1] if a else [z[j] for j in p]
    control=physical(plant,times,H,[domains(plant,k,t,H) for k,t in zip(keys,times)],5000)
    print('control',control[:2],flush=True);assert control[0]!=0
    ds=[{t:z for t in range(1,len(data[k])+1) if (z:=domains(data,k,t,H)) is not None} for k in keys]
    print([list(y) for y in ds],flush=True)
    records=[];w=None
    for times in product(*ds):
        ok,n,key=physical(data,times,H,[d[t] for d,t in zip(ds,times)],3000)
        records.append([times,ok,n])
        if key and not w:w=key;print('first',times,len(key['used']),flush=True)
    print({v:sum(r[1]==v for r in records) for v in [-1,0,1]})
    files=[P,CORPUS,P.with_name('fork_deadline_links.c'),P.with_name('fork_deadline_cost.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=records,keys=keys,witness=w,control=control,seed=2117,coordinates='raw zero-based header inclusive. raw1 reset, length sentinel for no trigger',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':
    threading.stack_size(32*1024*1024)
    with ThreadPoolExecutor(1) as pool:pool.submit(main).result()
