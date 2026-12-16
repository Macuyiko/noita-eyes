"""Independent verification of state-run coordinates and forced label equalities."""
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83
INV=np.array([0]+[pow(i,-1,P) for i in range(1,P)],np.int64)
PREVIOUS=ROOT/"experiments/two_tap_feedback/audit.py"
spec=spec_from_file_location("two_tap_audit",PREVIOUS)
source=module_from_spec(spec)
spec.loader.exec_module(source)


def equations(rows,ties,lag):
    parts=[]
    for group in ties:
        g=set(group)
        overlap=[s for s in parts if s&g]
        parts=[s for s in parts if not s&g]
        parts.append(g.union(*overlap))
    index={x:i for i,g in enumerate(parts) for x in g}
    data=set()
    coords=set()
    for g in parts:
        for (a,i),(b,j) in combinations(sorted(g),2):
            if all((a,i-k) in index and (b,j-k) in index and
                   index[a,i-k]==index[b,j-k] for k in range(1,lag+1)):
                coords.add((a,i,b,j))
                data.add(tuple(v for k in range(lag+1) for v in (rows[a][i-k],rows[b][j-k])))
    return data,coords


@njit
def contradiction(eq,a,b,c,x,y):
    # A compatible permutation can always be scaled and
    # shifted to q[x]=0 and q[y]=1. Eliminate that gauge
    # directly with one affine right-hand column.
    basis=np.zeros((P,P-1),np.int64)
    have=np.zeros(P,np.bool_)
    row=np.empty(P-1,np.int64)
    for item in eq:
        row[:]=0
        weights=(1,-1,-a,a,-b,b,-c,c)
        for i in range(8):
            u=item[i]
            if u==x:
                continue
            if u==y:
                row[-1]-=weights[i]
            else:
                pos=u-(u>x)-(u>y)
                row[pos]+=weights[i]
        placed=False
        for j in range(P-2):
            v=row[j]%P
            if not v:
                continue
            if have[j]:
                for t in range(j+1,P-1):
                    row[t]-=v*basis[j,t]
            else:
                have[j]=True
                inv=INV[v]
                for t in range(j+1,P-1):
                    basis[j,t]=row[t]*inv%P
                placed=True
                break
        if not placed and row[-1]%P:
            return True
    return False


@njit
def audit3(eq,proof):
    count=0
    for a in range(P):
        for b in range(P):
            for c in range(P):
                x,y=proof[a,b,c]
                if x>=0:
                    if not contradiction(eq,a,b,c,int(x),int(y)):
                        return count,a,b,c
                    count+=1
    return count,-1,-1,-1


def main():
    src=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    full=json.loads(src.read_bytes())["full"]
    assert sum(map(len,full.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    path=HERE/"result.json"
    data=json.loads(path.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in data["hashes"].items())
    result={}
    for name,r in data["results"].items():
        gap=11 if "11" in name else 12 if "12" in name else None
        rows=r.get("data",full)
        ties=source.policies(windows,gap,not name.startswith("gap"))
        eq,sites=equations(rows,ties,2)
        assert eq=={tuple(x) for x in r["eq"]}
        assert sites=={tuple(x) for x in r["coordinates"]}
        taps=source.exact(np.array(sorted(eq),np.int64))
        assert taps==[tuple(x[:2]) for x in r["survivors"]]
        result[name]=taps
        print(name,taps,flush=True)
    used=[src,coords,path,PREVIOUS,Path(__file__)]
    stage3=HERE/"order3_result.json"
    if stage3.exists():
        old=json.loads(stage3.read_bytes())
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in old["hashes"].items())
        one,_=equations(full,source.policies(windows,11,True),3)
        two,_=equations(full,source.policies(windows,12,True),3)
        assert one&two=={tuple(x) for x in old["eq"]}
        proof_file=HERE/"order3_proof.npy"
        proof=np.load(proof_file,allow_pickle=False)
        count,a,b,c=audit3(np.array(old["eq"],np.int64),proof)
        assert a<0 and count==P**3-len(old["survivors"]),(count,a,b,c)
        result["order3_verified_exclusions"]=count
        used.extend((stage3,proof_file))
        print("order3 verified",count,flush=True)
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in used})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
