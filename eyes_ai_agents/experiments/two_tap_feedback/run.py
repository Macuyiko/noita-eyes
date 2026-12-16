"""Enumerate linear feedback taps and exact forced-order collisions."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83
INV=np.array([0]+[pow(i,-1,P) for i in range(1,P)],np.int64)


def groups(windows,gap,registered):
    result=[]
    if registered:
        for a,i,b,j,n in windows:
            result.extend([((a,i+k),(b,j+k)) for k in range(n)])
    if gap:
        copies=(("E2",45),("E2",80),("W1",40),("W1",70))
        result.extend([tuple((n,s+k+2*(n=="W1" and k>=gap)) for n,s in copies)
                       for k in range(24)])
    return result


def equations(rows,ties):
    pairs=[]
    for a,*rest in ties:
        n,i=a
        for m,j in rest:
            assert min(i,j)>=2
            pairs.append(tuple(v for k in range(3) for v in (rows[n][i-k],rows[m][j-k])))
    return np.array(sorted(set(pairs)),np.int64)


@njit
def nullspace(eq,a,b):
    basis=np.zeros((P,P),np.int64)
    present=np.zeros(P,np.bool_)
    rank=0
    for x,y,u,v,w,z in eq:
        row=np.zeros(P,np.int64)
        row[x]+=1
        row[y]-=1
        row[u]-=a
        row[v]+=a
        row[w]-=b
        row[z]+=b
        row%=P
        for k in range(P):
            f=row[k]
            if not f:
                continue
            if not present[k]:
                inv=INV[f]
                for j in range(k,P):
                    basis[k,j]=row[j]*inv%P
                present[k]=True
                rank+=1
                break
            for j in range(k,P):
                row[j]=(row[j]-f*basis[k,j])%P
        if rank==P-1:
            return np.ones((P,1),np.int64)
    result=np.zeros((P,P-rank),np.int64)
    col=0
    for k in range(P-1,-1,-1):
        if present[k]:
            for j in range(k+1,P):
                scale=basis[k,j]
                if scale:
                    for r in range(P-rank):
                        result[k,r]=(result[k,r]-scale*result[j,r])%P
        else:
            result[k,col]=1
            col+=1
    return result


@njit
def scan(eq):
    rank_counts=np.zeros(P+1,np.int64)
    survivors=[]
    proof=np.full((P,P,2),-1,np.int64)
    for a in range(P):
        for b in range(P):
            space=nullspace(eq,a,b)
            rank_counts[P-space.shape[1]]+=1
            collision=False
            for x in range(P):
                for y in range(x):
                    if np.array_equal(space[x],space[y]):
                        collision=True
                        proof[a,b,0]=y
                        proof[a,b,1]=x
                        break
                if collision:
                    break
            if not collision:
                survivors.append((a,b,space.shape[1]))
    return rank_counts,survivors,proof


def decode(rows,a,b,q):
    return {n:[(q[x]-a*q[r[i-1]]-b*q[r[i-2]])%P
               for i,x in enumerate(r) if i>=2] for n,r in rows.items()}


def plant(rows,ties,seed):
    rng=Random(seed)
    q=rng.sample(range(P),P)
    inv=np.argsort(q).tolist()
    a,b=17,29
    parent={(n,i):(n,i) for n,r in rows.items() for i in range(2,len(r))}
    def root(x):
        while x!=parent[x]:
            x=parent[x]
        return x
    for x,*rest in ties:
        for y in rest:
            parent[root(y)]=root(x)
    values={x:rng.randrange(37) for x in sorted(set(parent.values()))}
    out={}
    for n,r in rows.items():
        seq=rng.sample(range(P),2)
        for i in range(2,len(r)):
            u=values[root((n,i))]
            seq.append(inv[(u+a*q[seq[-1]]+b*q[seq[-2]])%P])
        out[n]=seq
    return out,q,a,b


def inspect(rows,ties,truth=None):
    eq=equations(rows,ties)
    histogram,survivors,proof=scan(eq)
    if truth:
        q,a,b=truth
        assert any((a,b)==(x,y) for x,y,n in survivors)
        result=decode(rows,a,b,q)
        assert all(len({result[n][i-2] for n,i in tie})==1 for tie in ties)
    cases=[]
    for a,b,dim in survivors:
        entry=dict(a=a,b=b,dimension=dim)
        if dim==2:
            space=nullspace(eq,a,b)
            order=next(col for col in space.T if len(set(col))==P)
            q=[int((x-order[0])*pow(int((order[1]-order[0])%P),-1,P)%P) for x in order]
            assert sorted(q)==list(range(P))
            out=decode(rows,a,b,q)
            assert all(len({out[n][i-2] for n,i in tie})==1 for tie in ties)
            entry.update(order=q,distinct_inputs=len({x for r in out.values() for x in r}),
                         values=out)
        cases.append(entry)
    return dict(rows=len(eq),rank_counts=histogram.tolist(),survivors=cases,
                collision_examples=[proof[a,b].tolist() for a,b in ((0,0),(1,0),(0,1),(17,29))])


def main():
    source=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    result={}
    for name,gap,reg in (("registered",None,True),("gap11",11,False),("gap12",12,False),
                         ("joint11",11,True),("joint12",12,True)):
        ties=groups(windows,gap,reg)
        record=inspect(rows,ties)
        result[name]=record
        print(name,record["rows"],len(record["survivors"]),
              [(r["a"],r["b"],r["dimension"]) for r in record["survivors"][:15]],flush=True)
        if name.startswith("joint"):
            syn,q,a,b=plant(rows,ties,50800+gap)
            case=inspect(syn,ties,(q,a,b))
            case.update(truth=q,data=syn,taps=[a,b])
            result[name+"_plant"]=case
            print(name+"_plant",len(case["survivors"]),flush=True)
    paths=(source,coords,HERE/"PLAN.md",Path(__file__))
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
