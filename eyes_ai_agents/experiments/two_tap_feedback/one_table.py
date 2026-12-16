"""Exact collision screen when only one lag table is unrestricted."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from run import HERE,ROOT,P,equations,groups


def reduce(rows):
    basis={}
    for raw in rows:
        row=raw.copy()%P
        for i,v in sorted(basis.items()):
            if row[i]:
                row=(row-row[i]*v)%P
        nonzero=np.flatnonzero(row)
        if len(nonzero):
            i=int(nonzero[0])
            basis[i]=row*pow(int(row[i]),-1,P)%P
    return basis


def projection(eq,lag,scalar):
    rows=[]
    for a,b,p,q,r,s in eq:
        row=np.zeros(2*P,np.int64)
        row[P+a]+=1
        row[P+b]-=1
        if lag==1:
            c,d,e,f=p,q,r,s
        else:
            c,d,e,f=r,s,p,q
        row[c]-=1
        row[d]+=1
        row[P+e]-=scalar
        row[P+f]+=scalar
        rows.append(row)
    basis=reduce(rows)
    out={i-P:r[P:].copy() for i,r in basis.items() if i>=P}
    return out


def collision(basis):
    pivot=set(basis)
    free=[i for i in range(P) if i not in pivot]
    vec=np.zeros((P,len(free)),np.int64)
    for i,c in enumerate(free):
        vec[c,i]=1
    for i,row in sorted(basis.items(),reverse=True):
        vec[i]=-(row[i+1:]@vec[i+1:])%P
    seen={}
    for x,r in enumerate(vec):
        key=r.tobytes()
        if key in seen:
            return [seen[key],x]
        seen[key]=x
    return None


def main():
    corpus=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    prior=HERE/"result.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    old=json.loads(prior.read_bytes())["results"]
    data={}
    for name in old:
        gap=11 if "11" in name else 12 if "12" in name else None
        ties=groups(windows,gap,not name.startswith("gap"))
        eq=equations(old[name].get("data",rows),ties)
        result={}
        for lag in (1,2):
            records=[]
            for a in range(P):
                q=projection(eq,lag,a)
                records.append(dict(scalar=a,rank=len(q),collision=collision(q)))
            survivors=[r["scalar"] for r in records if r["collision"] is None]
            if name.endswith("plant"):
                assert (29 if lag==1 else 17) in survivors
            print(name,lag,len(survivors),survivors[:12],flush=True)
            result[lag]=records
        data[name]=result
    paths=(corpus,coords,prior,HERE/"ONE_TABLE_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=data,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"one_table_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
