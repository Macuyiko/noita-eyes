"""Check integer matching certificates in literal rotating coordinates."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83


@njit
def matrix(rows,lengths,d,s,k,weights):
    impossible=1000000
    result=np.zeros((P,P),np.int64)
    for n in range(len(rows)):
        for x in range(P):
            last=-1
            for t in range(lengths[n]):
                if rows[n,t]==x:
                    last=t
            old=np.zeros(P,np.int64)
            new=old.copy()
            for t in range(last,-1,-1):
                for slot in range(P):
                    if rows[n,t]==x:
                        new[slot]=old[(slot+d+s)%P] if slot<k else impossible
                    else:
                        partner=(slot-d)%P
                        # The first three head choices suffice to
                        # find an idle choice after excluding two.
                        idle=False
                        for candidate in range(min(3,k)):
                            if candidate!=slot and candidate!=partner:
                                idle=True
                                break
                        value=old[(slot+s)%P] if idle else impossible
                        if partner<k:
                            value=min(value,old[(partner+s)%P]+weights[n,t])
                        new[slot]=value
                old,new=new,old
            for slot in range(P):
                result[x,slot]=min(impossible,result[x,slot]+old[slot])
    return result


def verify(a,r,minimum):
    assert int(a[linear_sum_assignment(a)].sum())==minimum
    if "u" in r:
        u,v=np.array(r["u"]),np.array(r["v"])
        assert int(u.sum()+v.sum())==minimum
        assert np.all(u[:,None]+v[None,:]<=a)


def main():
    source=ROOT/"data/corpus.json"
    prior=ROOT/"experiments/naugam_offsets/reset_result.json"
    full=json.loads(source.read_bytes())["full"]
    assert sum(map(len,full.values()))==1036
    prior_rows=json.loads(prior.read_bytes())["results"]
    files=(HERE/"result.json",HERE/"sweep_result.json")
    weighted,sweep=[json.loads(p.read_bytes()) for p in files]
    for bundle in (weighted,sweep):
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in bundle["hashes"].items())
    audit={}
    for start in (0,1):
        rows=[r[start:] for r in full.values()]
        lengths=np.array(list(map(len,rows)),np.int64)
        packed=np.full((len(rows),max(lengths)),-1,np.int64)
        for i,r in enumerate(rows):
            packed[i,:len(r)]=r
        weights=(packed>=0).astype(np.int64)
        reports=sweep["results"][str(start)]
        saved={(d,s,k):low for d,s,k,low in reports["records"]}
        expected={(r["d"],r["s"],r["k"]) for r in prior_rows[f"raw{start}_gap0"]
                  if r["status"]=="open"}
        assert saved.keys()==expected and all(d for d,s,k in saved)
        budget=reports["budget"]
        assert budget==int(weights.sum())
        min_k=min(k for (d,s,k),bound in saved.items() if bound<=budget)
        certs={(r["d"],r["s"],r["k"]):r for r in reports["certificates"].values()}
        checked=0
        for (d,s,k),bound in saved.items():
            if k>min_k and (d,s,k) not in certs and (d,s)!=(33,8):
                continue
            m=matrix(packed,lengths,d,s,k,weights)
            verify(m,certs.get((d,s,k),{}),bound)
            checked+=1
        adaptive=0
        for r in weighted["results"][str(start)]:
            final=r["actual"][-1]
            if final["margin"]<=0:
                continue
            prices=np.array(final["weight"],np.int64)
            assert np.all(prices>=0) and np.all(prices[packed<0]==0)
            assert int(prices.sum())==final["total"]<final["lower"]
            m=matrix(packed,lengths,r["d"],r["s"],r["k"],prices)
            verify(m,final,final["lower"])
            adaptive+=1
        audit[start]=dict(checked_uniform=checked,checked_weighted=adaptive,minimum_open_k=min_k)
        print(start,audit[start],flush=True)
    paths=(source,prior,Path(__file__),*files)
    payload=dict(audit=audit,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
