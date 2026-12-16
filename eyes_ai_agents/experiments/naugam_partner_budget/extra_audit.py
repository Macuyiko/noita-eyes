"""Independently check local and shared-prefix budget certificates."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment

from audit import matrix, verify

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


@njit
def tree_matrix(parents,labels,active,d,s,k,price):
    p=83
    out=np.empty((p,p),np.int64)
    dp=np.empty((len(parents),p),np.int64)
    for card in range(p):
        dp[:,:]=0
        for v in range(len(parents)-1,0,-1):
            if not active[v,card]:
                continue
            source=parents[v]
            for slot in range(p):
                if labels[v]==card:
                    result=dp[v,(slot+d+s)%p] if slot<k else 1000000
                else:
                    q=(slot-d)%p
                    result=dp[v,(slot+s)%p] if k>2 else 1000000
                    if k<=2:
                        for h in range(k):
                            if h!=slot and h!=q:
                                result=dp[v,(slot+s)%p]
                    if q<k:
                        result=min(result,price[v]+dp[v,(q+s)%p])
                dp[source,slot]=min(1000000,dp[source,slot]+result)
        out[card]=dp[0]
    return out


def main():
    corpus=ROOT/"data/corpus.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    triefile=HERE/"trie_result.json"
    localfile=HERE/"local_result.json"
    trie,local=[json.loads(p.read_bytes()) for p in (triefile,localfile)]
    for data in (trie,local):
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in data["hashes"].items())
    prefixes={():0}
    parent=[-1]
    labels=[-1]
    needed=[set()]
    for seq in rows.values():
        body=tuple(seq[1:])
        for j in range(1,len(body)+1):
            word=body[:j]
            if word not in prefixes:
                prefixes[word]=len(parent)
                parent.append(prefixes[word[:-1]])
                labels.append(word[-1])
                needed.append(set())
            needed[prefixes[word]].update(body[j-1:])
    active=np.array([[x in s for x in range(83)] for s in needed])
    assert trie["budget"]==len(parent)-1
    records={(d,s,k):v for d,s,k,v in trie["results"]}
    min_k=min(k for (d,s,k),v in records.items() if v<=trie["budget"])
    keys={(d,s,k) for d,s,k,v in trie["extra"]}
    keys.update((d,s,k) for d,s,k in records if k<=min_k)
    keys.add((33,8,41))
    for d,s,k in keys:
        a=tree_matrix(np.array(parent),np.array(labels),active,d,s,k,np.ones(len(parent),np.int64))
        cert=trie["certificates"].get(str(k),{})
        if tuple(cert.get(x) for x in ("d","s","k"))!=(d,s,k):
            cert={}
        verify(a,cert,records[d,s,k])
    result=dict(trie_checked=len(keys),local_checked={})
    for start,records in local["results"].items():
        seq=[a[int(start):] for a in rows.values()]
        lengths=np.array(list(map(len,seq)),np.int64)
        packed=np.full((len(seq),max(lengths)),-1,np.int64)
        for i,r in enumerate(seq):
            packed[i,:len(r)]=r
        count=0
        for r in records:
            q=r["actual"]
            if q["max_margin"]<=0:
                continue
            weights=np.array(q["price"],np.int64)
            assert np.all(weights>=0) and np.all(weights[packed<0]==0)
            assert int(weights.sum())==q["budget"]<q["lower"]
            a=matrix(packed,lengths,r["d"],r["s"],r["k"],weights)
            verify(a,q,q["lower"])
            count+=1
        result["local_checked"][start]=count
    timingfile=HERE/"timing_result.json"
    timing=json.loads(timingfile.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in timing["hashes"].items())
    count=0
    for r in timing["results"]["1"]:
        last=r["actual"][-1]
        if last["margin"]<=0:
            continue
        price=np.array(last["price"],np.int64)
        assert price[0]==0 and np.all(price>=0)
        assert price.sum()==last["total"]<last["lower"]
        m=tree_matrix(np.array(parent),np.array(labels),active,r["d"],r["s"],r["k"],price)
        verify(m,last,last["lower"])
        count+=1
    result["timing_checked"]=count
    print(result)
    paths=(corpus,triefile,localfile,timingfile,HERE/"audit.py",Path(__file__))
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"extra_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
