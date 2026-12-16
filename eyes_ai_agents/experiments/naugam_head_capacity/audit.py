"""Independent integer replay of head and occupancy capacity certificates."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def observed_tree(rows):
    ids={():0}
    parents=[-1]
    symbols=[-1]
    observed=[set()]
    for r in rows.values():
        full=tuple(r)
        for j in range(1,len(full)+1):
            q=full[:j]
            if q not in ids:
                ids[q]=len(ids)
                parents.append(ids[q[:-1]])
                symbols.append(q[-1])
                observed.append(set())
            observed[ids[q]].update(full[j-1:])
    return np.array(parents),np.array(symbols),np.array([[x in q for x in range(83)]
                                                         for q in observed])


@njit
def physical(parents,symbols,observed,d,s,k,head,slot):
    p=83
    a=np.empty((p,p),np.int64)
    dp=np.empty((len(parents),p),np.int64)
    for x in range(p):
        dp[:,:]=0
        for v in range(len(parents)-1,0,-1):
            if not observed[v,x]:
                continue
            for q in range(p):
                next_cost=1000000
                if symbols[v]==x:
                    tail=dp[v,(q+d+s)%p]
                    if q<k and tail<1000000:
                        next_cost=tail-head[v,q]
                else:
                    partner=(q-d)%p
                    for h in range(min(3,k)):
                        if h!=q and h!=partner:
                            next_cost=dp[v,(q+s)%p]
                            break
                    if partner<k and dp[v,(partner+s)%p]<1000000:
                        next_cost=min(next_cost,dp[v,(partner+s)%p]+head[v,partner])
                parent=parents[v]
                if dp[parent,q]==1000000 or next_cost==1000000:
                    dp[parent,q]=1000000
                else:
                    dp[parent,q]+=next_cost+slot[v,q]
        a[x,:]=dp[0]
    return a


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    files=(HERE/"result.json",HERE/"occupancy_result.json")
    audit={}
    for path in files:
        if not path.exists():
            continue
        result=json.loads(path.read_bytes())
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
        caps={}
        for start,entries in result.get("cases",result.get("results")).items():
            tree=observed_tree({n:r[int(start):] for n,r in rows.items()})
            checked=0
            for item in entries:
                record=item.get("actual",item)
                cert=record.get("certificate")
                if not cert:
                    continue
                head=np.array(cert.get("head",cert.get("price")),np.int64)
                slot=np.array(cert.get("slot",np.zeros((len(tree[0]),83),np.int64)),np.int64)
                assert np.all(head>=0) and np.all(slot>=0)
                matrix=physical(*tree,item["d"],item["s"],item["k"],head,slot)
                lower=int(matrix[linear_sum_assignment(matrix)].sum())
                u,v=np.array(cert["u"]),np.array(cert["v"])
                assert np.all(u[:,None]+v[None,:]<=matrix)
                assert lower==int(u.sum()+v.sum())>int(slot.sum())
                assert lower-int(slot.sum())==record["history"][-1]
                checked+=1
            caps[start]=checked
        audit[path.name]=caps
        print(path.name,caps,flush=True)
    used=[source,Path(__file__),*(p for p in files if p.exists())]
    payload=dict(results=audit,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                      for p in used})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
