"""Certified fractional cover bounds for compact finite-state alphabets."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/"experiments/finite_permutation_state"
sys.path.insert(0,str(OLD))
from run import ties


def cover(rows,groups,h):
    raw={frozenset(rows[n][i] for n,i in g) for g in groups}
    raw|={frozenset([x]) for x in range(83)}
    largest=sorted((a for a in raw if not any(a<b for b in raw)),key=lambda a:tuple(sorted(a)))
    masks=[sum(1<<x for x in a) for a in largest]
    options={0}
    for a in masks:
        options.update(a|b for b in tuple(options) if (a|b).bit_count()<=h)
    ix=[]
    columns=[]
    supports=[]
    for b in sorted(options-{0}):
        hit=[i for i,a in enumerate(masks) if a&b==a]
        if hit:
            ix.extend(hit)
            columns.extend([len(supports)]*len(hit))
            supports.append(b)
    A=csc_matrix((np.ones(len(ix)),(ix,columns)),shape=(len(masks),len(supports)))
    result=linprog(np.ones(len(supports)),A_ub=-A,b_ub=-np.ones(len(masks)),
                   bounds=(0,None),method="highs")
    assert result.success
    denominator=1000000
    values=np.maximum(0,np.floor(-result.ineqlin.marginals*denominator)).astype(np.int64)
    high=int(max(A.T@values))
    if high>denominator:
        values=values*denominator//high
    assert all(sum(int(values[i]) for i,a in enumerate(masks) if a&b==a)<=denominator
               for b in supports)
    bound=(int(values.sum())+denominator-1)//denominator
    return dict(bound=bound,dual=values.tolist(),denominator=denominator,
                masks=[sorted(s) for s in largest],options=len(supports),
                relaxed_objective=result.fun)


def main():
    src=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    w=json.loads(rel.read_bytes())["maximal"]
    result={}
    for gap in (11,12):
        for trim in (0,1):
            for h in (4,5):
                p=cover(rows,ties(w,gap,bool(trim)),h)
                result[f"{gap}_{trim}_{h}"]=p
                print(gap,trim,h,p["bound"],p["relaxed_objective"],p["options"],flush=True)
    paths=(src,rel,HERE/"INVENTORY_PLAN.md",OLD/"run.py",Path(__file__))
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"inventory.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
