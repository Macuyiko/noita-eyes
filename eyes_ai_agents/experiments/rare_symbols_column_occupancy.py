"""Conditional panel occupancy under within-column exchange of equally sized groups."""
from pathlib import Path
from hashlib import sha256
from itertools import permutations,product
import json
import numpy as np
from numba import njit

def tables(rows):
    n=max(map(len,rows))
    panels=len(rows)
    values=np.full((n,panels),-1,dtype=np.int64)
    group=np.full_like(values,-1)
    sizes=np.zeros_like(values)
    observed=np.full_like(values,-1)
    for t in range(n):
        labels=[]
        for i,r in enumerate(rows):
            if t>=len(r):continue
            c=r[t]
            observed[t,i]=c
            if c not in labels:labels.append(c)
            g=labels.index(c);group[t,i]=g;sizes[t,g]+=1
        values[t,:len(labels)]=labels
    bounds=[0]+[t for t in range(1,n) if not (set(rows[i][t] for i in range(panels) if len(rows[i])>t)&set(rows[i][t-1] for i in range(panels) if len(rows[i])>=t))]+[n]
    return values,group,sizes,observed,np.array(bounds)

@njit
def draw(values,group,sizes,bounds,counts,seed):
    np.random.seed(seed)
    n,m=values.shape
    out=np.full_like(values,-1)
    hist=np.zeros(84,np.int64);specific=np.zeros(83,np.int64);joint=0
    tries=np.zeros(len(bounds)-1,np.int64)
    for _ in range(counts):
        seen=np.zeros((83,m),np.int64)
        for k in range(len(bounds)-1):
            a,b=bounds[k],bounds[k+1]
            while True:
                tries[k]+=1
                valid=True
                for t in range(a,b):
                    v=values[t].copy()
                    # Fisher-Yates independently within each multiplicity class.
                    for g in range(m-1,0,-1):
                        if sizes[t,g]==0:continue
                        eligible=np.empty(m,np.int64);total=0
                        for h in range(g+1):
                            if sizes[t,h]==sizes[t,g]:
                                eligible[total]=h;total+=1
                        h=eligible[np.random.randint(total)]
                        v[h],v[g]=v[g],v[h]
                    for i in range(m):
                        g=group[t,i]
                        if g<0:continue
                        c=v[g];out[t,i]=c
                        if t>a and c==out[t-1,i]:valid=False
                    if not valid:break
                if valid:break
        for t in range(n):
            for i in range(m):
                if out[t,i]>=0:seen[out[t,i],i]+=1
        num=0
        for c in range(83):
            if seen[c].max()==1:specific[c]+=1;num+=1
        joint+=int(seen[0].max()==1 and seen[27].max()==1)
        hist[num]+=1
    return hist,specific,joint,tries,out

def verify_sample(original,out):
    assert np.array_equal(original<0,out<0)
    for a,b in zip(original,out):
        assert sorted(a)==sorted(b)
        assert np.array_equal(a[:,None]==a,b[:,None]==b)
    assert not np.any((out[1:]>=0)&(out[1:]==out[:-1]))

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',Path(__file__)]
    data=json.loads(files[0].read_bytes())['full']
    rows=list(data.values());vs,g,ss,orig,bounds=tables(rows)
    # Tiny exhaustive conditional oracle, including a copied pair, an adjacent
    # column sharing a label, and one panel which ends before the others.
    toy=[[0,1,2],[0,2,27],[1,0],[27,1,0]]
    tv,tg,ts,to,tb=tables(toy)
    candidates=[]
    for row in to:
        candidates.append([p for p in set(permutations(row)) if np.array_equal(row<0,np.array(p)<0)
                           and np.array_equal(row[:,None]==row,np.equal.outer(p,p))])
    accepted=[np.array(p) for p in product(*candidates) if not np.any((np.array(p)[1:]>=0)&(np.array(p)[1:]==np.array(p)[:-1]))]
    exact=sum(all(sum(c==0 for c in row)<=1 for row in arr.T) for arr in accepted)/len(accepted)
    _,sc,_,_,one=draw(tv,tg,ts,tb,10000,20241)
    verify_sample(to,one)
    assert abs(sc[0]/10000-exact)<.025
    runs=50000
    hist,specific,joint,tries,out=draw(vs,g,ss,bounds,runs,2024)
    verify_sample(orig,out)
    actual=[c for c in range(83) if max(row.count(c) for row in rows)==1]
    result=dict(runs=runs,seed=2024,observed=actual,hist=hist[:1+np.flatnonzero(hist)[-1]].tolist(),
                at_least_two=int(hist[2:].sum()),named_pair=int(joint),by_label=specific.tolist(),
                block_lengths=np.diff(bounds).tolist(),block_proposals=tries.tolist(),oracle=dict(assignments=len(accepted),exact=exact,estimated=sc[0]/10000),
                coords='All 1036 raw[0:end) with header. Each offset retains its exact label multiset and partition of panels by equality. Independent uniform permutations among same-size panel groups per column, conditioned on no within-panel doubles by whole-block rejection. Break blocks only across disjoint adjacent column alphabets. Exact conditional sampling; Monte Carlo estimates. All target exposed. No shifted-match or longer within-panel return constraints.',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=1))
    print(actual,result['hist'],specific[[0,27]],joint,result['at_least_two'],result['oracle'])
if __name__=='__main__':main()
