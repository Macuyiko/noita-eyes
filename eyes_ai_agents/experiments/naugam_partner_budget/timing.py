"""Dual prices on shared swap times at the narrowest remaining widths."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from run import HERE, ROOT, P, INF, assignment
from trie import layout, contains, source


@njit
def dynamic(parent,value,depth,seen,d,s,k,price):
    matrix=np.empty((P,P),np.int64)
    dp=np.empty((len(parent),P),np.int64)
    moved=np.zeros((P,len(parent),P),np.uint8)
    for x in range(P):
        dp[:,:]=0
        for n in range(len(parent)-1,0,-1):
            if not seen[x,n]:
                continue
            m=parent[n]
            shift=(depth[n]*s)%P
            for q in range(P):
                h=(q+shift)%P
                partner=(q-d)%P
                h2=(partner+shift)%P
                if x==value[n]:
                    result=dp[n,(q+d)%P] if h<k else INF
                else:
                    result=dp[n,q] if k>(h<k)+(h2<k) else INF
                    v=dp[n,partner]+price[n] if h2<k else INF
                    if v<result:
                        result=v
                        moved[x,n,q]=1
                dp[m,q]=min(INF,dp[m,q]+result)
        matrix[x,:]=dp[0]
    return matrix,moved


@njit
def demand(parent,value,seen,moved,key,d):
    visits=np.zeros(len(parent),np.int64)
    position=np.empty(len(parent),np.int64)
    for x in range(P):
        position[0]=key[x]
        for n in range(1,len(parent)):
            if not seen[x,n]:
                continue
            q=position[parent[n]]
            if value[n]==x:
                q=(q+d)%P
            elif moved[x,n,q]:
                visits[n]+=1
                q=(q-d)%P
            position[n]=q
    return visits


def score(rows,d,s,k,truth=None):
    tree=layout(rows)
    seen=contains(*tree[:2])
    price=np.full(len(tree[0]),16,np.int64)
    price[0]=0
    output=[]
    for it in range(64):
        a,path=dynamic(*tree,seen,d,s,k,price)
        key,u,v=assignment(a)
        lower=int(a[np.arange(P),key].sum())
        total=int(price.sum())
        assert lower==int(u.sum()+v.sum()) and np.all(u[:,None]+v[None,:]<=a)
        if truth is not None:
            assert a[np.arange(P),truth].sum()<=total
        item=dict(iteration=it,lower=lower,total=total,margin=lower-total)
        output.append(item)
        if lower>total:
            item.update(price=price.tolist(),u=u.tolist(),v=v.tolist())
            break
        counts=demand(*tree[:2],seen,path,key,d)
        assert int((price*counts).sum())==lower
        price=np.maximum(1,price+np.clip(counts-1,-1,4))
        price[0]=0
    return output


def main():
    corpus=ROOT/"data/corpus.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    sweep=HERE/"sweep_result.json"
    trie=HERE/"trie_result.json"
    units=json.loads(sweep.read_bytes())["results"]
    tree=json.loads(trie.read_bytes())
    excluded={(d,s,k) for d,s,k,m in tree["results"] if m>tree["budget"]}
    output={}
    for start in (0,1):
        unit=units[str(start)]
        open_rows=[(d,s,k) for d,s,k,m in unit["records"]
                   if m<=unit["budget"] and (not start or (d,s,k) not in excluded)]
        cap=min(k for d,s,k in open_rows)
        jobs=[p for p in open_rows if p[2]==cap]+[(33,8,41)]
        data={n:a[start:] for n,a in rows.items()}
        records=[]
        for d,s,k in jobs:
            if (d,s)!=(33,8):
                # Generate a full-shape physical plant without
                # assuming the example parameters of the trie helper.
                from run import plant
                synthetic,true=plant(data,d,s,k,50429)
            else:
                synthetic,deck=source.plant(data,50429)
                true=np.argsort(deck)
            control=score(synthetic,d,s,k,true)
            actual=score(data,d,s,k)
            rec=dict(d=d,s=s,k=k,actual=actual,plant=control)
            records.append(rec)
            best=max(actual,key=lambda r:r["margin"])
            print(start,d,s,k,best["iteration"],best["margin"],len(actual),flush=True)
        output[start]=records
    paths=(corpus,sweep,trie,HERE/"TIMING_PLAN.md",HERE/"run.py",HERE/"trie.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"timing_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
