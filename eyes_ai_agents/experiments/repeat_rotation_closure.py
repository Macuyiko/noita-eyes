"""Linear consequences of read-head ties and equal per-letter rotations over F83."""
from pathlib import Path
from itertools import combinations
import hashlib,json
import numpy as np
from numba import njit
here=Path(__file__).parent
src=here.parent/"data/corpus.json";data=json.loads(src.read_bytes())["full"]
assert sum(map(len,data.values()))==1036
win=[("W1",30,"E2",35,22),("W1",34,"W1",64,26),("E2",39,"E2",74,24)]
P=83
def system(data):
    cells=[(p,i) for p in ("W1","E2") for i in range(1,len(data[p])+1)]
    index={c:i+83 for i,c in enumerate(cells)}
    C=len(cells)+83
    def point(p,i,after=False):
        v=np.zeros(C,np.int16);v[data[p][i]]=1;v[index[p,i+int(after)]]=-1;return v
    def eq(p,i,q,j):
        return [point(p,i,b)-point(q,j,b) for b in (False,True)]
    rows=[];extras=[]
    for i in range(1,25):rows+=eq("W1",i,"E2",i)
    start=np.zeros(C,np.int16);start[index["W1",1]]=1;start[index["E2",1]]=-1;rows.append(start)
    for k,(p,t,q,s,n) in enumerate(win):
        ct=data[p][t:t+n]
        for j,c in enumerate(ct):
            vals=eq(p,t+j,q,s+j)
            if ct.count(c)>1:rows+=vals
            else:extras.append(((k,j),vals))
    obs=[(p,i) for p,i in cells if i<len(data[p])]
    return np.array(rows),extras,np.array([point(p,i) for p,i in obs]),np.array([point(p,i,True) for p,i in obs]),obs
@njit
def kernel(eq):
    a=eq.copy()%83;m,n=a.shape;rank=0;piv=[]
    for col in range(n):
        pos=rank
        while pos<m and a[pos,col]==0:pos+=1
        if pos==m:continue
        row=a[pos].copy();a[pos]=a[rank]
        inv=1
        while inv*int(row[col])%83!=1:inv+=1
        row=row*inv%83;a[rank]=row
        for k in range(m):
            if k!=rank and a[k,col]:a[k]=(a[k]-a[k,col]*row)%83
        piv.append(col);rank+=1
    free=[j for j in range(n) if j not in piv]
    ans=np.zeros((n,len(free)),np.int16)
    for i,j in enumerate(free):
        ans[j,i]=1
        for k,c in enumerate(piv):ans[c,i]=(-a[k,j])%83
    return ans
def close(eq,reads,after,cardcoords):
    basis=kernel(eq).astype(np.int64)
    while True:
        roots=cardcoords@basis%83;heads=reads@basis%83;post=after@basis%83
        seen={}
        for c,r in enumerate(roots):
            key=r.tobytes()
            if key in seen:return None,(seen[key],c)
            seen[key]=c
        seen={};new=[]
        for i,r in enumerate(heads):
            key=r.tobytes()
            if key in seen:
                delta=post[i]-post[seen[key]]
                if delta.any():new.append(delta)
            else:seen[key]=i
        if not new:return basis,None
        basis=basis@kernel(np.array(new))%83
def project(data):
    eq,extras,r,a,obs=system(data);cards=np.eye(eq.shape[1],dtype=np.int16)[:83]
    # Matrix products may exceed int16 on dense projections.
    r=r.astype(np.int64);a=a.astype(np.int64);cards=cards.astype(np.int64)
    base,c=close(eq,r,a,cards)
    assert c is None
    base=base.astype(np.int64)
    rr=r@base%83;aa=a@base%83;cc=cards@base%83
    add=np.array([np.array(v,dtype=np.int64)@base%83 for _,v in extras])
    return extras,rr,aa,cc,add,obs
if __name__=="__main__":
    extras,r,a,cc,add,obs=project(data)
    def test(ids):
        b,c=close(add[list(ids)].reshape(-1,add.shape[-1]),r,a,cc)
        return c
    labels=[key for key,v in extras]
    full=list(range(len(add)))
    print("full",test(full),flush=True)
    order=full.copy()
    for i in full:
        trial=[j for j in order if j!=i]
        if test(trial) is not None:order=trial
    print("irreducible",[(labels[i]) for i in order],test(order),flush=True)
    singles=[];pairs=[]
    for i in full:
        c=test([i])
        if c:singles.append([labels[i],c])
    for i,j in combinations(full,2):
        c=test([i,j])
        if c:pairs.append([labels[i],labels[j],c])
    print("single and double",singles,pairs,flush=True)
    # Positive controls: manufacture exact head ties on physical rotation streams.
    rng=np.random.default_rng(1696);plant_hashes=[]
    for _ in range(12):
        deck=rng.permutation(83);steps=rng.integers(0,83,18)
        pt=rng.integers(0,18,80)
        phase=0;ct=[];truth=[*np.argsort(deck),0]
        for h in pt:
            ct.append(int(deck[(phase+h)%83]));phase=(phase+steps[h])%83;truth.append(phase)
        before=np.zeros((80,164),dtype=np.int64);post=before.copy()
        for i,c in enumerate(ct):
            before[i,c]=post[i,c]=1;before[i,83+i]=-1;post[i,84+i]=-1
        ties=[(i,j) for i in range(80) for j in range(i) if pt[i]==pt[j]]
        eq=np.array([v[i]-v[j] for i,j in ties for v in (before,post)])
        assert np.all((eq@truth)%83==0)
        _,collision=close(eq,before,post,np.eye(164,dtype=np.int64)[:83]);assert collision is None
        plant_hashes.append(hashlib.sha256(deck.tobytes()+steps.tobytes()+pt.tobytes()).hexdigest())
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(plant_hashes=plant_hashes,singles=singles,pairs=pairs,irreducible=[labels[i] for i in order],collision=test(order),scope="All W1/E2 body cells raw1+, common root. Three sparse repeat sets plus candidate ties. Any letter-dependent rotations and injective fixed heads. Forced collision is sufficient for exclusion. Prior exposure.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
