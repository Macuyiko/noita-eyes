"""Exact dual certificates with both output coverage and readout capacity."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds,LinearConstraint,linprog,milp
from scipy.sparse import csc_matrix,vstack
from scipy.sparse.csgraph import maximum_bipartite_matching

from inventory import HERE,ROOT,OLD,ties


def color(supports,h):
    # Pad the bipartite output graph to an H-regular
    # multigraph, then decompose it into H matchings.
    n=83
    real=np.zeros((n,n),np.int64)
    for u,b in enumerate(supports):
        for x in b:
            real[u,x]=1
    mat=real.copy()
    source=h-mat.sum(axis=1)
    sink=h-mat.sum(axis=0)
    assert min(source)>=0 and min(sink)>=0
    j=0
    for i,d in enumerate(source):
        while d:
            while not sink[j]:
                j+=1
            z=min(d,sink[j])
            mat[i,j]+=z
            sink[j]-=z
            d-=z
    result=[]
    for _ in range(h):
        match=maximum_bipartite_matching(csc_matrix(mat>0),perm_type="column")
        assert min(match)>=0
        for i,j in enumerate(match):
            mat[i,j]-=1
            if real[i,j]:
                real[i,j]-=1
        result.append(match[:len(supports)].tolist())
    assert not np.any(mat) and not np.any(real)
    assert all(set(s)<=set(row[u] for row in result) for u,s in enumerate(supports))
    return result


def solve(rows,groups,h):
    raw={frozenset(rows[n][i] for n,i in g) for g in groups}
    raw|={frozenset([x]) for x in range(83)}
    largest=sorted((a for a in raw if not any(a<b for b in raw)),key=lambda s:tuple(sorted(s)))
    needs=[sum(1<<x for x in a) for a in largest]
    unions={0}
    for a in needs:
        unions.update(a|b for b in tuple(unions) if (a|b).bit_count()<=h)
    supports=sorted(unions-{0})
    ids=[]
    cols=[]
    values=[]
    for j,b in enumerate(supports):
        hits=[i for i,a in enumerate(needs) if a&b==a]
        labs=[len(needs)+x for x in range(83) if b>>x&1]
        ids.extend(hits+labs)
        cols.extend([j]*(len(hits)+len(labs)))
        values.extend([-1]*len(hits)+[1]*len(labs))
    a=csc_matrix((np.array(values,float),(ids,cols)),shape=(len(needs)+83,len(supports)))
    rhs=np.array([-1]*len(needs)+[h]*83)
    objective=np.ones(len(supports))
    lp=linprog(objective,A_ub=a,b_ub=rhs,bounds=(0,None),method="highs")
    if lp.status==2:
        # Nonnegative Farkas prices. Every code has nonpositive
        # net contribution but the inventory would demand more.
        coefficients=np.array([-1]*len(needs)+[h]*83)
        inequalities=vstack((-a.T,np.ones((1,len(rhs)))))
        proof=linprog(coefficients,A_ub=inequalities,
                      b_ub=np.r_[np.zeros(len(supports)),1],bounds=(0,None),method="highs")
        assert proof.success and proof.fun<0
        scale=1000000
        y=np.maximum(0,np.floor(proof.x[:len(needs)]*scale)).astype(np.int64)
        z=np.maximum(0,np.ceil(proof.x[len(needs):]*scale)).astype(np.int64)
        assert int(y.sum()-h*z.sum())>0
        for b in supports:
            value=sum(int(y[i]) for i,p in enumerate(needs) if p&b==p)
            value-=sum(int(z[x]) for x in range(83) if b>>x&1)
            assert value<=0
        return dict(status="INFEASIBLE_CERTIFIED",cover_prices=y.tolist(),capacity_prices=z.tolist(),
                    requirements=[sorted(s) for s in largest],margin=int(y.sum()-h*z.sum()))
    assert lp.success,lp.message
    scale=1000000
    y=np.maximum(0,np.floor(-lp.ineqlin.marginals[:len(needs)]*scale)).astype(np.int64)
    z=np.maximum(0,np.ceil(-lp.ineqlin.marginals[len(needs):]*scale)).astype(np.int64)
    bound=1
    for b in supports:
        value=sum(int(y[i]) for i,p in enumerate(needs) if p&b==p)
        value-=sum(int(z[x]) for x in range(83) if b>>x&1)
        bound=max(bound,value)
    scale=max(scale,bound)
    total=int(y.sum()-h*z.sum())
    lower=(total+scale-1)//scale
    res=milp(objective,integrality=np.ones(len(supports),np.uint8),
             bounds=Bounds(0,1),constraints=LinearConstraint(a,-np.inf,rhs),
             options=dict(time_limit=15))
    report=dict(bound=lower,lp=lp.fun,status=int(res.status),denominator=scale,
                cover_prices=y.tolist(),capacity_prices=z.tolist(),requirements=[sorted(s) for s in largest])
    if res.x is not None:
        key=[{x for x in range(83) if b>>x&1} for b,t in zip(supports,res.x) if t>0.5]
        assert all(any(s<=b for b in key) for s in raw)
        assert max(sum(x in b for b in key) for x in range(83))<=h
        assert all(len(b)<=h for b in key)
        enc=color(key,h)
        report.update(size=len(key),supports=[sorted(b) for b in key],encode=enc)
    return report


def main():
    src=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    out={}
    for gap in (11,12):
        for trim in (0,1):
            for h in (4,5):
                r=solve(rows,ties(windows,gap,bool(trim)),h)
                out[f"{gap}_{trim}_{h}"]=r
                print(gap,trim,h,r.get("bound"),r.get("size"),r["status"],flush=True)
    paths=(src,coords,HERE/"CAPACITY_PLAN.md",HERE/"inventory.py",OLD/"run.py",Path(__file__))
    payload=dict(results=out,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"capacity.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
