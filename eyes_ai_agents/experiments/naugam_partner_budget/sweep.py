"""Apply the uniform partner budget to all preceding survivors."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from run import HERE, ROOT, P, assignment, costs, packed


def main():
    source=ROOT/"data/corpus.json"
    prior=ROOT/"experiments/naugam_offsets/reset_result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    previous=json.loads(prior.read_bytes())["results"]
    result={}
    for start in (0,1):
        a,lengths=packed({n:v[start:] for n,v in rows.items()})
        price=(a>=0).astype(np.int64)
        budget=int(price.sum())
        records=[]
        cert={}
        histogram=Counter()
        for q in previous[f"raw{start}_gap0"]:
            if q["status"]!="open":
                continue
            d,s,k=q["d"],q["s"],q["k"]
            if not d:
                # No partner moves are possible when the swap is identity.
                continue
            matrix,_,_=costs(a,lengths,d,s,k,price)
            key,u,v=assignment(matrix)
            lower=int(matrix[np.arange(P),key].sum())
            assert lower==int(u.sum()+v.sum())
            assert np.all(u[:,None]+v[None,:]<=matrix)
            records.append([d,s,k,lower])
            if lower>budget:
                histogram[k]+=1
                cert.setdefault(k,dict(d=d,s=s,k=k,lower=lower,u=u.tolist(),v=v.tolist()))
        open_rows=[r for r in records if r[3]<=budget]
        result[start]=dict(budget=budget,records=records,certificates=cert)
        print(start,len(records),"excluded",sum(histogram.values()),
              "min open K",min(r[2] for r in open_rows),"exclude by K",sorted(histogram.items()),
              flush=True)
    paths=(source,prior,HERE/"SWEEP_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"sweep_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
