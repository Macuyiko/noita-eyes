import itertools,json
from pathlib import Path
from hashlib import sha256
import numpy as np

def reduce(rows,n):
    m=np.array(rows,np.int64).reshape(-1,n+1)%83
    piv=[];k=0
    for j in range(n):
        ix=np.flatnonzero(m[k:,j])
        if not len(ix):continue
        i=ix[0]+k;m[[k,i]]=m[[i,k]]
        m[k]=m[k]*pow(int(m[k,j]),-1,83)%83
        f=m[:,j].copy();f[k]=0;m=(m-f[:,None]*m[k])%83
        piv.append(j);k+=1
    if np.any(m[k:,-1]):return None
    free=sorted(set(range(n))-set(piv))
    base=np.zeros((n,len(free)+1),np.int64)
    for i,j in enumerate(free):base[j,i]=1
    for i,j in enumerate(piv):base[j,:-1]=-m[i,free]%83;base[j,-1]=m[i,-1]
    return base

def evaluate():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'affine_master_two_cut_obstruction.json',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full'];w,e,two=panels['W4'],panels['E5'],panels['E2']
    m=np.zeros((66,84),dtype=np.int64)
    for i in range(33,99):
        z=int(i>=66);m[i-33,e[i]]+=1;m[i-33,w[i+1+z]]-=76;m[i-33,-1]=z
    master=reduce(m,83);d=(master[two[74:106]]-master[two[39:71]])%83
    def feasible(intervals):
        eq=[]
        for a,b in intervals:
            if b-a>1:eq.extend(d[a+1:b]-d[a])
        n=d.shape[1]-1
        if not len(eq):return True
        eq=np.array(eq)
        eq[:,-1]*=-1
        basis=reduce(eq,n)
        if basis is None:return False
        forms=master[:,:-1]@basis
        forms[:,-1]+=master[:,-1]
        return len(set(map(tuple,forms%83)))==83
    valid={(i,j):feasible([(i,j)]) for i in range(32) for j in range(i+1,33)}
    # Interval hitting yields an explicit lower bound and avoids enumerating
    # millions of doomed omission sets. Every bad run must contain an omission.
    bad=sorted((s for s,ok in valid.items() if not ok),key=lambda s:(s[1],-s[0]))
    disjoint=[];end=0
    for a,b in bad:
        if a>=end:disjoint.append((a,b));end=b
    def possible(q,left):
        if left==0:
            if q==32 or valid[q,32]:yield ()
            return
        for t in range(q,33-left):
            if t>q and not valid[q,t]:break
            for tail in possible(t+1,left-1):yield (t,)+tail
    cases=[];survivors=[]
    for k in range(len(disjoint),33):
        local=0
        for deleted in possible(0,k):
            local+=1
            bounds=(-1,*deleted,32);segs=[(a+1,b) for a,b in zip(bounds,bounds[1:]) if b>a+1]
            if feasible(segs):survivors.append([39+i for i in deleted])
        cases.append(dict(deletions=k,locally_open=local,jointly_open=len(survivors)))
        print(cases[-1],flush=True)
        if survivors:break
    return dict(disjoint_impossible_intervals=[(39+a,39+b) for a,b in disjoint],cases=cases,surviving_minimum_patterns=survivors,coords='Raw0. Same 66 West/East ties and unique affine stride76 from prior exact audit; E2[39:71) compared with E2[74:106). Each unbroken equal-input run requires one constant master-coordinate displacement even with arbitrary many fixed per-letter cuts. Each dropped position releases that constant freely. Reject inconsistent linear systems and identically coincident distinct card coordinates. Surviving solutions in this linear relaxation alone do not ensure simultaneous injectivity over F83 or physical replay. All target exposed.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files})
if __name__=='__main__':
    out=evaluate();Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
