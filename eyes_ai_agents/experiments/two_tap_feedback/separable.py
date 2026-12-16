"""Eliminate two arbitrary additive lag tables before imposing a permutation."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from ortools.sat.python import cp_model

from run import HERE, ROOT, P, equations, groups


def echelon(eq):
    basis={}
    for a,b,c,d,e,f in eq:
        row=np.zeros(3*P,np.int64)
        for i,j in ((c,d),(P+e,P+f),(2*P+b,2*P+a)):
            row[i]-=1
            row[j]+=1
        row%=P
        for pivot,vector in sorted(basis.items()):
            if row[pivot]:
                row=(row-row[pivot]*vector)%P
        nz=np.flatnonzero(row)
        if len(nz):
            pivot=int(nz[0])
            basis[pivot]=row*pow(int(row[pivot]),-1,P)%P
    return basis


def solve(rows,ties):
    basis=echelon(equations(rows,ties))
    projected=[r[2*P:] for j,r in basis.items() if j>=2*P]
    model=cp_model.CpModel()
    q=[model.new_int_var(0,P-1,f"q{i}") for i in range(P)]
    model.add_all_different(q)
    model.add(q[0]==0)
    model.add(q[1]==1)
    for i,r in enumerate(projected):
        signed=[(int(x)+41)%P-41 for x in r]
        low=sum(min(0,x)*(P-1) for x in signed)
        high=sum(max(0,x)*(P-1) for x in signed)
        quotient=model.new_int_var(-((-low)//P),high//P,f"m{i}")
        model.add(sum(c*x for c,x in zip(signed,q) if c)==P*quotient)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=12
    solver.parameters.num_search_workers=1
    solver.parameters.random_seed=508
    status=solver.solve(model)
    report=dict(status=solver.status_name(status),rank=len(basis),projected=len(projected),
                seconds=solver.wall_time)
    if status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        return report
    order=np.array([solver.value(x) for x in q])
    values=np.concatenate((np.zeros(2*P,np.int64),order))
    for i,r in sorted(basis.items(),reverse=True):
        if i<2*P:
            values[i]=-int(r[i+1:]@values[i+1:])%P
    assert all(r@values%P==0 for r in basis.values())
    f,g,q=values.reshape((3,P)).tolist()
    decoded=decode(rows,f,g,q)
    assert all(len({decoded[n][i-2] for n,i in tie})==1 for tie in ties)
    report.update(f=f,g=g,q=q,distinct_inputs=len({x for r in decoded.values() for x in r}))
    return report


def decode(rows,f,g,q):
    inv=np.argsort(q).tolist()
    out={}
    for n,r in rows.items():
        decoded=[(q[r[i]]-f[r[i-1]]-g[r[i-2]])%P for i in range(2,len(r))]
        seq=r[:2]
        for u in decoded:
            seq.append(inv[(u+f[seq[-1]]+g[seq[-2]])%P])
        assert seq==r
        out[n]=decoded
    return out


def main():
    source=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    prior=HERE/"result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    saved=json.loads(prior.read_bytes())["results"]
    result={}
    for name,gap,reg in (("registered",None,True),("gap11",11,False),("gap12",12,False),
                         ("joint11",11,True),("joint12",12,True)):
        ties=groups(windows,gap,reg)
        r=solve(rows,ties)
        result[name]=r
        print(name,r["status"],r["rank"],r["projected"],r.get("distinct_inputs"),flush=True)
        if name.startswith("joint"):
            synthetic=saved[name+"_plant"]["data"]
            planted=solve(synthetic,ties)
            assert "q" in planted
            result[name+"_plant"]=planted
            if "q" in r:
                prefix=solve(rows,ties[:-8])
                if "q" in prefix:
                    out=decode(rows,prefix["f"],prefix["g"],prefix["q"])
                    prefix["reserve"]=[[out[n][i-2] for n,i in tie] for tie in ties[-8:]]
                    print(name,"reserved",sum(len(set(a))==1 for a in prefix["reserve"]),flush=True)
                result[name+"_prefix"]=prefix
    paths=(source,coords,prior,HERE/"SEPARABLE_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"separable_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
