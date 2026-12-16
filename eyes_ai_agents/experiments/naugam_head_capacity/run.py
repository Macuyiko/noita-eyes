"""Dual certificates coupling swap partner demands to the exact read head."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/"experiments/naugam_partner_budget"
sys.path.insert(0,str(OLD))
from run import assignment, P, INF
from trie import layout,contains,costs_trie
from topology_control import plant


@njit
def dynamic(parent,value,depth,seen,d,s,k,price):
    out=np.empty((P,P),np.int64)
    dp=np.empty((len(parent),P),np.int64)
    moved=np.zeros((P,len(parent),P),np.uint8)
    for card in range(P):
        dp[:,:]=0
        for n in range(len(parent)-1,0,-1):
            if not seen[card,n]:
                continue
            m=parent[n]
            shift=(depth[n]*s)%P
            for q in range(P):
                h=(q+shift)%P
                partner=(q-d)%P
                h2=(partner+shift)%P
                if card==value[n]:
                    tail=dp[n,(q+d)%P]
                    best=tail-price[n,h] if h<k and tail<INF else INF
                else:
                    best=dp[n,q] if k>(h<k)+(h2<k) else INF
                    tail=dp[n,partner]
                    if h2<k and tail<INF and tail+price[n,h2]<best:
                        best=tail+price[n,h2]
                        moved[card,n,q]=1
                if dp[m,q]==INF or best==INF:
                    dp[m,q]=INF
                else:
                    dp[m,q]+=best
        out[card,:]=dp[0,:]
    return out,moved


@njit
def demand(parent,value,depth,seen,moved,key,d,s,k):
    visits=np.zeros((len(parent),k),np.int64)
    position=np.empty(len(parent),np.int64)
    for card in range(P):
        position[0]=key[card]
        for n in range(1,len(parent)):
            if not seen[card,n]:
                continue
            q=position[parent[n]]
            if value[n]==card:
                visits[n,(q+depth[n]*s)%P]-=1
                q=(q+d)%P
            elif moved[card,n,q]:
                q=(q-d)%P
                visits[n,(q+depth[n]*s)%P]+=1
            position[n]=q
    return visits


def score(rows,d,s,k,truth=None):
    tree=layout(rows)
    seen=contains(*tree[:2])
    price=np.full((len(tree[0]),k),16,np.int64)
    price[0]=0
    history=[]
    for iteration in range(128):
        a,path=dynamic(*tree,seen,d,s,k,price)
        key,u,v=assignment(a)
        bound=int(a[np.arange(P),key].sum())
        assert bound==int(u.sum()+v.sum()) and np.all(u[:,None]+v[None,:]<=a)
        if truth is not None:
            assert int(a[np.arange(P),truth].sum())<=0
        if iteration==0:
            old=costs_trie(*tree,seen,d,s,k)
            key0,_,_=assignment(old)
            assert bound==16*(int(old[np.arange(P),key0].sum())-(len(tree[0])-1))
        history.append(bound)
        if bound>0:
            return dict(history=history,certificate=dict(price=price.tolist(),u=u.tolist(),v=v.tolist()))
        over=demand(*tree,seen,path,key,d,s,k)
        assert int((price*over).sum())==bound
        price=np.maximum(1,price+np.clip(over,-1,4))
        price[0]=0
    return dict(history=history)


def main():
    src=ROOT/"data/corpus.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    sweep=OLD/"sweep_result.json"
    tree=OLD/"trie_result.json"
    prior=json.loads(sweep.read_bytes())["results"]
    tr=json.loads(tree.read_bytes())
    bad={(d,s,k) for d,s,k,low in tr["results"] if low>tr["budget"]}
    cases={}
    for start in (0,1):
        data={n:r[start:] for n,r in rows.items()}
        current=prior[str(start)]
        jobs=[(d,s,k) for d,s,k,l in current["records"]
              if k==22 and l<=current["budget"] and (not start or (d,s,k) not in bad)]
        jobs.append((33,8,41))
        output=[]
        for d,s,k in jobs:
            synthetic,truth=plant(data,d,s,k)
            positive=score(synthetic,d,s,k,truth)
            actual=score(data,d,s,k)
            output.append(dict(d=d,s=s,k=k,actual=actual,plant=positive))
            print(start,d,s,k,actual["history"][0],max(actual["history"]),
                  len(actual["history"]),max(positive["history"]),flush=True)
        cases[start]=output
    paths=(src,sweep,tree,HERE/"PLAN.md",OLD/"run.py",OLD/"trie.py",
           OLD/"topology_control.py",Path(__file__))
    payload=dict(cases=cases,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
