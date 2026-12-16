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
    assert all(hh[a]==hh[b] for a,b in ties)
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
    fun=ct.CDLL(str(Path(tempfile.gettempdir())/'eyes2119.dll')).solve
    ptr=lambda v:ct.c_void_p(v.ctypes.data)
    def loc(k,i):
        j=keys.index(k);t=times[j]
        return (j+1 if i>t else 0,rows[k][i],i-(t+1 if i>t else 1))
    ll=[]
    for a,b in ties:

        u,c,i=loc(*a);v,y,j=loc(*b)
        ll.append([u,c,v,y,(j-i)%83])
    ll.extend([ll[0]]*(79-len(ll)))
    links=np.array(ll,dtype=np.int32)
    ok=fun(ptr(d),ptr(edges),4,ptr(hint),cap,ptr(ans),ptr(links))
    if ok!=1:return ok,int(ans[0]),None
    root=np.argsort(ans[2:85]).tolist();p=ans[-83:].tolist()
    used=replay(rows,times,h,root,p)
    return 1,int(ans[0]),dict(root=root,perm=p,used=used,times=times,hash=hashlib.sha256(json.dumps([root,p]).encode()).hexdigest())
from fork_insert_fold import h3,west
from collections import Counter
import fork_insert_keys as phys
def main():
    global ties
    weak=[]
    for group in [west[:33],west[33:]]:
        pairs=[(data[k][s],data[l][t]) for (k,s),(l,t) in group]
        weak.extend(x for x,p in zip(group,pairs) if pairs.count(p)>1)
    assert len(weak)==22
    source=P.with_name('fork_insert_fold.json')
    pool=json.loads(source.read_text())['results']['cycle83']
    rng=random.Random(2120)
    out=[]
    for mode in ('four','weak_plus','all'):
        ties=[(a,b) for a,b in h3+west if b[1] in (73,76)] if mode=='four' else h3+weak+[west[71-33]] if mode=='weak_plus' else h3+west
        assert len(ties)==len(set(ties))
        stats=Counter();key=None
        for it in range(600):
            a,b,c=rng.choice(pool)
            times=[c,b,a]
            gaps=sorted(rng.randrange(1,38) for _ in range(10))
            h={0}|{2*i+sum(g<=i for g in gaps) for i in range(1,37)}
            dd=[domains(data,k,t,h) for k,t in zip(keys,times)]
            if None in [None for z in dd if z is None]:stats['empty']+=1;continue
            ok,n,key=physical(data,times,h,dd,1500)
            stats[str(ok)]+=1
            if key:
                key['layout']=sorted(h)
                break
        print(mode,len(ties),stats,key and key['times'],flush=True)
        out.append(dict(mode=mode,ties=ties,stats=stats,key=key))
    files=[P,source,CORPUS,P.with_suffix('.c'),P.with_name('fork_insert_fold.py'),P.with_name('rotation_lower.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,seed=2120,coordinates='raw zero-based header inclusive. raw1 common reset. E4 W4 E5',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':
    threading.stack_size(32*1024*1024)
    with ThreadPoolExecutor(1) as pool:pool.submit(main).result()
