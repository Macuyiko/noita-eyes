"""Fixed panel and half-panel prices for localized capacity conflicts."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from run import HERE, ROOT, P, assignment, costs, packed, plant


def schedules(a,lengths):
    early=np.zeros_like(a)
    late=np.zeros_like(a)
    for i,n in enumerate(lengths):
        early[i,:n//2]=1
        late[i,n//2:n]=1
    yield "all_first",early
    yield "all_second",late
    for i in range(len(lengths)):
        for name,weight in (("panel",early+late),("first",early),("second",late)):
            only=np.zeros_like(a)
            only[i]=weight[i]
            yield f"{name}_{i}",only


def screen(rows,d,s,k,truth=None):
    a,lengths=packed(rows)
    max_margin=None
    tested=0
    for name,price in schedules(a,lengths):
        matrix,_,_=costs(a,lengths,d,s,k,price)
        key,u,v=assignment(matrix)
        lower=int(matrix[np.arange(P),key].sum())
        budget=int(price.sum())
        assert lower==int(u.sum()+v.sum()) and np.all(u[:,None]+v[None,:]<=matrix)
        tested+=1
        if truth is not None:
            assert matrix[np.arange(P),truth].sum()<=budget
        margin=lower-budget
        max_margin=margin if max_margin is None else max(max_margin,margin)
        if margin>0:
            return dict(tested=tested,max_margin=max_margin,schedule=name,lower=lower,
                        budget=budget,price=price.tolist(),u=u.tolist(),v=v.tolist())
    return dict(tested=tested,max_margin=max_margin)


def main():
    corpus=ROOT/"data/corpus.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    sweep=HERE/"sweep_result.json"
    previous=json.loads(sweep.read_bytes())["results"]
    output={}
    for start in (0,1):
        rows_start={n:a[start:] for n,a in rows.items()}
        prior=previous[str(start)]
        seeds=[(d,s,k) for d,s,k,lower in prior["records"] if k<=24 and lower<=prior["budget"]]
        seeds.append((33,8,41))
        records=[]
        for i,(d,s,k) in enumerate(seeds):
            synthetic,known=plant(rows_start,d,s,k,504900+i)
            p=screen(synthetic,d,s,k,known)
            r=screen(rows_start,d,s,k)
            records.append(dict(d=d,s=s,k=k,actual=r,plant=p))
            if r["max_margin"]>0 or (d,s)==(33,8):
                print(start,d,s,k,r.get("schedule"),r["max_margin"],p["max_margin"],flush=True)
        output[start]=records
        print(start,len(records),"excluded",sum(r["actual"]["max_margin"]>0 for r in records),
              "minimum open",min(r["k"] for r in records if r["actual"]["max_margin"]<=0),
              flush=True)
    paths=(corpus,sweep,HERE/"LOCAL_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"local_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
