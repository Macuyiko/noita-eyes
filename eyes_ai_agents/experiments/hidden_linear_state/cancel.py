"""Cancel symbolic relative traces before applying any recurrence coefficients."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from run import HERE,ROOT,P,old,CASES,components


def windows(rows,ties,d):
    links={p for group in components(ties) for p in combinations(group,2)}
    cells=[]
    for (a,i),(b,j) in sorted(links):
        if all(((a,i-k),(b,j-k)) in links for k in range(1,d+1)):
            seq=tuple(x for k in range(d,-1,-1) for x in (rows[a][i-k],rows[b][j-k]))
            cells.append((seq,(a,i,b,j)))
    return cells


def gauge(cells,d):
    size=len(cells)
    features=(d+1)*P
    before={}
    after={}
    for i,(seq,where) in enumerate(cells):
        row=np.zeros(features,np.int64)
        for t in range(d+1):
            row[t*P+seq[2*t]]+=1
            row[t*P+seq[2*t+1]]-=1
        row%=P
        proof=np.zeros(size,np.int64)
        proof[i]=1
        for p,(other,w) in sorted(before.items()):
            c=row[p]
            if c:
                row=(row-c*other)%P
                proof=(proof-c*w)%P
        cols=np.flatnonzero(row[:d*P])
        if len(cols):
            p=int(cols[0])
            c=pow(int(row[p]),-1,P)
            before[p]=(row*c%P,proof*c%P)
            continue
        row=row[-P:]
        for p,(other,w) in sorted(after.items()):
            c=row[p]
            if c:
                row=(row-c*other)%P
                proof=(proof-c*w)%P
        cols=np.flatnonzero(row)
        if len(cols)==2:
            return certificate(cells,d,row,proof),len(after)
        if len(cols):
            p=int(cols[0])
            c=pow(int(row[p]),-1,P)
            after[p]=(row*c%P,proof*c%P)
    for i in range(P):
        for j in range(i):
            row=np.zeros(P,np.int64)
            row[i]=1
            row[j]=P-1
            proof=np.zeros(size,np.int64)
            for p,(other,w) in sorted(after.items()):
                c=row[p]
                if c:
                    row=(row-c*other)%P
                    proof=(proof+c*w)%P
            if not np.any(row):
                target=np.zeros(P,np.int64)
                target[i]=1
                target[j]=P-1
                return certificate(cells,d,target,proof),len(after)
    return None,len(after)


def certificate(cells,d,target,proof):
    combo=[dict(weight=int(w),end=where,sequence=seq)
           for w,(seq,where) in zip(proof,cells,strict=True) if w]
    actual=np.zeros((d+1,P),np.int64)
    for r in combo:
        for t in range(d+1):
            a,b=r["sequence"][2*t:2*t+2]
            actual[t,a]+=r["weight"]
            actual[t,b]-=r["weight"]
    assert np.all(actual[:-1]%P==0) and np.array_equal(actual[-1]%P,target)
    return dict(d=d,pair=np.flatnonzero(target).tolist(),target=target.tolist(),terms=combo)


def evaluate(rows,ties,other=None):
    output=[]
    strongest=None
    for d in range(1,50):
        cells=windows(rows,ties,d)
        if other is not None:
            pool={q for q,site in windows(rows,other,d)}
            cells=[(q,site) for q,site in cells if q in pool]
        if not cells:
            break
        # An early literal cancellation can use just a few rows.
        cells=sorted(set(cells),key=lambda p:(len(set(p[0])),p))
        proof,r=gauge(cells,d)
        if proof:
            strongest=proof
        output.append(dict(order=d,windows=len(cells),proved=proof is not None))
    return dict(orders=output,strongest=strongest)


def main():
    src=ROOT/"data/corpus.json"
    c=ROOT/"experiments/marker_policy_dependence/result.json"
    prior=HERE/"result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    coords=json.loads(c.read_bytes())["maximal"]
    old_results=json.loads(prior.read_bytes())["results"]
    data={}
    for name,gap,reg in CASES:
        ties=old.groups(coords,gap,reg)
        r=evaluate(rows,ties)
        data[name]=r
        proof=r["strongest"]
        print(name,(proof["d"],proof["pair"],len(proof["terms"])) if proof else None,flush=True)
        if name.startswith("joint"):
            fixture=old_results[name+"_plant"]["data"]
            assert gauge(windows(fixture,ties,2),2)[0] is None
    ties=old.groups(coords,11,True)
    alternate=old.groups(coords,12,True)
    r=evaluate(rows,ties,alternate)
    data["shared_joint"]=r
    proof=r["strongest"]
    print("shared_joint",(proof["d"],proof["pair"],len(proof["terms"])) if proof else None,flush=True)
    paths=(src,c,prior,HERE/"CANCEL_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=data,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"cancel_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
