"""Independent exact finite-field audit using an affine gauge."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83
INV=np.array([0]+[pow(i,-1,83) for i in range(1,83)],np.int64)


def policies(windows,gap,registered):
    out=[]
    if registered:
        for a,i,b,j,n in windows:
            out.extend([[(a,i+k),(b,j+k)] for k in range(n)])
    if gap:
        for k in range(24):
            out.append([(n,s+k+2*(n=="W1" and k>=gap))
                        for n,s in (("E2",45),("E2",80),("W1",40),("W1",70))])
    return out


def differences(rows,groups):
    pair=set()
    for group in groups:
        a,i=group[0]
        for b,j in group[1:]:
            pair.add(tuple(rows[n][t] for n,t in ((a,i),(b,j),(a,i-1),(b,j-1),
                                                  (a,i-2),(b,j-2))))
    return np.array(sorted(pair),np.int64)


@njit
def check(eq,a,b):
    # Move q0=0 and q1=1 to the affine right-hand column.
    m=np.zeros((len(eq),P-1),np.int64)
    for i,edge in enumerate(eq):
        for j,w in enumerate((1,-1,-a,a,-b,b)):
            x=edge[j]
            if x>=2:
                m[i,x-2]+=w
            elif x==1:
                m[i,-1]-=w
    m%=P
    rank=0
    columns=np.full(P-2,-1,np.int64)
    for k in range(P-2):
        pivot=-1
        for i in range(rank,len(m)):
            if m[i,k]:
                pivot=i
                break
        if pivot<0:
            continue
        tmp=m[pivot].copy()
        m[pivot]=m[rank]
        m[rank]=tmp
        scale=INV[m[rank,k]]
        for j in range(k,P-1):
            m[rank,j]=m[rank,j]*scale%P
        for i in range(len(m)):
            if i==rank:
                continue
            factor=m[i,k]
            if factor:
                for j in range(k,P-1):
                    m[i,j]=(m[i,j]-factor*m[rank,j])%P
        columns[k]=rank
        rank+=1
    for i in range(rank,len(m)):
        if m[i,-1]:
            return False
    form=np.zeros((P,P-1),np.int64)
    form[1,-1]=1
    for k,r in enumerate(columns):
        if r<0:
            form[k+2,k]=1
        else:
            form[k+2,-1]=m[r,-1]
            for j,q in enumerate(columns):
                if q<0:
                    form[k+2,j]=(-m[r,j])%P
    for x in range(P):
        for y in range(x):
            if np.array_equal(form[x],form[y]):
                return False
    return True


@njit
def exact(eq):
    survivors=[]
    for a in range(P):
        for b in range(P):
            if check(eq,a,b):
                survivors.append((a,b))
    return survivors


def main():
    src=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    actual=json.loads(src.read_bytes())["full"]
    assert sum(map(len,actual.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    scalar=HERE/"result.json"
    prior=json.loads(scalar.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in prior["hashes"].items())
    report={}
    for name,r in prior["results"].items():
        gap=11 if "11" in name else 12 if "12" in name else None
        ties=policies(windows,gap,not name.startswith("gap"))
        rows=r.get("data",actual)
        eq=differences(rows,ties)
        assert len(eq)==r["rows"]
        candidates=exact(eq)
        assert candidates==[(q["a"],q["b"]) for q in r["survivors"]]
        if "truth" in r:
            assert candidates==[tuple(r["taps"])]
            q=r["truth"]
            recovered=r["survivors"][0].get("order")
            target=[(x-q[0])*pow((q[1]-q[0])%P,-1,P)%P for x in q]
            if recovered is not None:
                assert target==recovered
            a,b=r["taps"]
            assert all((q[x]-q[y]-a*(q[u]-q[v])-b*(q[w]-q[z]))%P==0
                       for x,y,u,v,w,z in eq)
        report[name]=candidates
        print(name,len(candidates),flush=True)
    paths=(src,coords,scalar,Path(__file__))
    payload=dict(report=report,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                      for p in paths})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
