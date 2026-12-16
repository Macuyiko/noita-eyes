"""Count shared-prefix swaps only once in the capacity budget."""
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import numpy as np
from numba import njit

from run import HERE, ROOT, P, INF, assignment, costs, packed

prior_code=ROOT/"experiments/naugam_common_key/run.py"
spec=spec_from_file_location("trie_plant",prior_code)
source=module_from_spec(spec)
spec.loader.exec_module(source)


def layout(rows):
    children=[{}]
    parent=[-1]
    value=[-1]
    depth=[-1]
    for seq in rows.values():
        n=0
        for t,x in enumerate(seq):
            if x not in children[n]:
                children[n][x]=len(children)
                children.append({})
                parent.append(n)
                value.append(x)
                depth.append(t)
            n=children[n][x]
    return tuple(np.array(a,np.int64) for a in (parent,value,depth))


@njit
def contains(parent,value):
    seen=np.zeros((P,len(parent)),np.bool_)
    for n in range(len(parent)-1,0,-1):
        seen[value[n],n]=True
        seen[:,parent[n]] |= seen[:,n]
    return seen


@njit
def costs_trie(parent,value,depth,seen,d,s,k):
    matrix=np.empty((P,P),np.int64)
    deck=np.empty((len(parent),P),np.int64)
    for x in range(P):
        deck[:,:]=0
        for n in range(len(parent)-1,0,-1):
            if not seen[x,n]:
                continue
            y=value[n]
            m=parent[n]
            for pos in range(P):
                h=(pos+depth[n]*s)%P
                partner=(pos-d)%P
                h2=(partner+depth[n]*s)%P
                if y==x:
                    cost=deck[n,(pos+d)%P] if h<k else INF
                else:
                    can_idle=k>(h<k)+(h2<k)
                    idle=deck[n,pos] if can_idle else INF
                    moved=deck[n,partner]+1 if h2<k else INF
                    cost=min(idle,moved)
                deck[m,pos]=min(INF,deck[m,pos]+cost)
        matrix[x,:]=deck[0,:]
    return matrix


def main():
    corpus=ROOT/"data/corpus.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior=ROOT/"experiments/naugam_offsets/reset_result.json"
    old=json.loads(prior.read_bytes())["results"]
    sweep=HERE/"sweep_result.json"
    unit=json.loads(sweep.read_bytes())["results"]["1"]
    scores={(d,s,k):bound for d,s,k,bound in unit["records"]}
    assert len(set(a[0] for a in rows.values()))==len(rows)
    arrays,lengths=packed(rows)
    all_prefix=layout(rows)
    actual=costs_trie(*all_prefix,contains(*all_prefix[:2]),33,8,41)
    independent,_,_=costs(arrays,lengths,33,8,41,(arrays>=0).astype(np.int64))
    assert np.array_equal(actual,independent)
    data={n:a[1:] for n,a in rows.items()}
    plant,key=source.plant(data,50483)
    plant_layout=layout(plant)
    truth=costs_trie(*plant_layout,contains(*plant_layout[:2]),33,8,41)
    p,q=np.arange(P),np.argsort(key)
    assert truth[p,q].sum()<=len(plant_layout[0])-1
    prepared=layout(data)
    seen=contains(*prepared[:2])
    budget=len(prepared[0])-1
    results=[]
    cert={}
    extra=[]
    histogram=Counter()
    for r in old["raw1_gap0"]:
        if r["status"]!="open":
            continue
        d,s,k=r["d"],r["s"],r["k"]
        assert d
        matrix=costs_trie(*prepared,seen,d,s,k)
        key,u,v=assignment(matrix)
        lower=int(matrix[p,key].sum())
        assert lower==int(u.sum()+v.sum()) and np.all(u[:,None]+v[None,:]<=matrix)
        results.append([d,s,k,lower])
        if lower>budget:
            histogram[k]+=1
            if scores[d,s,k]<=unit["budget"]:
                extra.append([d,s,k,lower])
            cert.setdefault(k,dict(d=d,s=s,k=k,lower=lower,u=u.tolist(),v=v.tolist()))
    print("budget",budget,"tested",len(results),"excluded",sum(histogram.values()),
          "extra beyond paths",len(extra),"min open",min(k for d,s,k,v in results if v<=budget),
          "example",next(v for d,s,k,v in results if (d,s)==(33,8)),flush=True)
    paths=(corpus,prior,sweep,prior_code,HERE/"TRIE_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(budget=budget,results=results,certificates=cert,extra=extra,
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"trie_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
