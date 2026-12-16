"""Price coincident card slots as well as shared partner moves."""
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location("head_capacity",HERE/"run.py")
core=module_from_spec(spec)
spec.loader.exec_module(core)
ROOT,OLD,P,INF=core.ROOT,core.OLD,core.P,core.INF


@njit
def matrix(parent,value,depth,seen,d,s,k,head,slot):
    a=np.empty((P,P),np.int64)
    dp=np.empty((len(parent),P),np.int64)
    action=np.zeros((P,len(parent),P),np.uint8)
    for x in range(P):
        dp[:,:]=0
        for n in range(len(parent)-1,0,-1):
            if not seen[x,n]:
                continue
            m=parent[n]
            t=(depth[n]*s)%P
            for q in range(P):
                h=(q+t)%P
                b=(q-d)%P
                j=(b+t)%P
                if value[n]==x:
                    tail=dp[n,(q+d)%P]
                    v=tail-head[n,h] if h<k and tail<INF else INF
                else:
                    v=dp[n,q] if k>(h<k)+(j<k) else INF
                    tail=dp[n,b]
                    if j<k and tail<INF and tail+head[n,j]<v:
                        v=tail+head[n,j]
                        action[x,n,q]=1
                if dp[m,q]==INF or v==INF:
                    dp[m,q]=INF
                else:
                    dp[m,q]+=v+slot[n,h]
        a[x,:]=dp[0]
    return a,action


@njit
def usage(parent,value,depth,seen,action,key,d,s,k):
    hs=np.zeros((len(parent),k),np.int64)
    occ=np.zeros((len(parent),P),np.int64)
    pos=np.empty(len(parent),np.int64)
    for x in range(P):
        pos[0]=key[x]
        for n in range(1,len(parent)):
            if not seen[x,n]:
                continue
            q=pos[parent[n]]
            h=(q+depth[n]*s)%P
            occ[n,h]+=1
            if x==value[n]:
                hs[n,h]-=1
                q=(q+d)%P
            elif action[x,n,q]:
                q=(q-d)%P
                hs[n,(q+depth[n]*s)%P]+=1
            pos[n]=q
    return hs,occ


def score(data,d,s,k,known=None):
    tree=core.layout(data)
    seen=core.contains(*tree[:2])
    head=np.full((len(tree[0]),k),16,np.int64)
    slot=np.zeros((len(tree[0]),P),np.int64)
    head[0]=0
    history=[]
    for i in range(128):
        a,action=matrix(*tree,seen,d,s,k,head,slot)
        key,u,v=core.assignment(a)
        lower=int(a[np.arange(P),key].sum())
        assert lower==int(u.sum()+v.sum()) and np.all(u[:,None]+v[None,:]<=a)
        capacity=int(slot.sum())
        if known is not None:
            assert int(a[np.arange(P),known].sum())<=capacity
        margin=lower-capacity
        history.append(margin)
        if margin>0:
            return dict(history=history,certificate=dict(head=head.tolist(),slot=slot.tolist(),
                        u=u.tolist(),v=v.tolist(),lower=lower,capacity=capacity))
        hs,occ=usage(*tree,seen,action,key,d,s,k)
        assert int((hs*head).sum()+(occ*slot).sum())==lower
        head=np.maximum(1,head+np.clip(hs,-1,4))
        slot=np.maximum(0,slot+np.clip(occ-1,-1,3))
        head[0]=0
    return dict(history=history)


def main():
    corpus=ROOT/"data/corpus.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    sweep=OLD/"sweep_result.json"
    trie=OLD/"trie_result.json"
    old=json.loads(sweep.read_bytes())["results"]
    shared=json.loads(trie.read_bytes())
    failed={(d,s,k) for d,s,k,m in shared["results"] if m>shared["budget"]}
    results={}
    controls={}
    for start in (0,1):
        data={n:a[start:] for n,a in rows.items()}
        previous=old[str(start)]
        allowed=[(d,s,k) for d,s,k,m in previous["records"] if m<=previous["budget"]
                 and (not start or (d,s,k) not in failed)]
        reports=[]
        for width in (23,24):
            current=[]
            for d,s,k in [p for p in allowed if p[2]==width]:
                result=score(data,d,s,k)
                current.append(dict(d=d,s=s,k=k,**result))
                print(start,d,s,k,max(result["history"]),len(result["history"]),flush=True)
            reports.extend(current)
            if any("certificate" not in r for r in current):
                break
        result=score(data,33,8,41)
        reports.append(dict(d=33,s=8,k=41,**result))
        results[start]=reports
        controls[start]=[]
        first=next((r for r in reports if r["k"]==23),None)
        for d,s,k in [(first["d"],first["s"],23),(33,8,41)]:
            synthetic,known=core.plant(data,d,s,k)
            p=score(synthetic,d,s,k,known)
            controls[start].append(dict(d=d,s=s,k=k,**p))
            assert "certificate" not in p
    paths=(corpus,sweep,trie,HERE/"OCCUPANCY_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=results,controls=controls,
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"occupancy_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
