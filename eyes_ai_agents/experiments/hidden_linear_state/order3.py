"""Exhaustive third-order characteristic polynomial screen."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

from run import HERE,ROOT,P,old,components

INV=np.array([0]+[pow(i,-1,P) for i in range(1,P)],np.int64)


def relations(rows,ties):
    pairs={p for g in components(ties) for p in combinations(g,2)}
    return {tuple(v for k in range(4) for v in (rows[a][i-k],rows[b][j-k]))
            for (a,i),(b,j) in pairs
            if all(((a,i-k),(b,j-k)) in pairs for k in range(1,4))}


@njit
def forced(eq,a,b,c):
    basis=np.zeros((P,P),np.int64)
    seen=np.zeros(P,np.bool_)
    rank=0
    row=np.empty(P,np.int64)
    weights=(1,-1,-a,a,-b,b,-c,c)
    for cell in eq:
        row[:]=0
        for j in range(8):
            row[cell[j]]+=weights[j]
        for i in range(P):
            v=row[i]%P
            if not v:
                row[i]=0
                continue
            if seen[i]:
                for j in range(i+1,P):
                    row[j]-=v*basis[i,j]
                row[i]=0
                continue
            row[i]=v
            x=-1
            multiple=False
            for j in range(i+1,P):
                row[j]%=P
                if row[j]:
                    if x<0:
                        x=j
                    else:
                        multiple=True
            if x>=0 and not multiple:
                return i,x,-1
            inv=INV[v]
            for j in range(i,P):
                basis[i,j]=row[j]*inv%P
            rank+=1
            if rank==P-1:
                return 0,1,rank
            seen[i]=True
            break
    space=np.zeros((P,P-rank),np.int64)
    c=0
    for i in range(P-1,-1,-1):
        if seen[i]:
            for j in range(i+1,P):
                if basis[i,j]:
                    for k in range(P-rank):
                        space[i,k]=(space[i,k]-basis[i,j]*space[j,k])%P
        else:
            space[i,c]=1
            c+=1
    for i in range(P):
        for j in range(i):
            if np.array_equal(space[i],space[j]):
                return j,i,rank
    return -1,-1,rank


@njit
def scan(eq):
    proof=np.empty((P,P,P,2),np.int8)
    early=0
    survivors=[]
    for a in range(P):
        for b in range(P):
            for c in range(P):
                i,j,r=forced(eq,a,b,c)
                proof[a,b,c,0]=i
                proof[a,b,c,1]=j
                early+=r<0
                if i<0:
                    survivors.append((a,b,c,P-r))
    return proof,early,survivors


def plant(rows,ties):
    rng=Random(51003)
    q=rng.sample(range(P),P)
    inv=np.argsort(q).tolist()
    inp={}
    for g in sorted(components(ties)):
        u=rng.randrange(37)
        inp.update((cell,u) for cell in g)
    a,b,c=17,29,11
    output={}
    for name,r in rows.items():
        x,y,z=rng.sample(range(P),3)
        eyes=[]
        for t in range(len(r)):
            u=inp.get((name,t),rng.randrange(37))
            eyes.append(inv[(x+u*u)%P])
            x,y,z=(y+u)%P,(z+2*u)%P,(c*x+b*y+a*z+u*u*u)%P
        output[name]=eyes
    return output,q,(a,b,c)


def main():
    src=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    one=old.groups(windows,11,True)
    two=old.groups(windows,12,True)
    common=relations(rows,one)&relations(rows,two)
    eq=np.array(sorted(common,key=lambda r:(len(set(r)),r)),np.int64)
    fixture,q,taps=plant(rows,one)
    check=np.array(sorted(relations(fixture,one)),np.int64)
    assert forced(check,*taps)[0]==-1
    assert all(sum(c*q[x] for x,c in zip(row,(1,-1,-taps[0],taps[0],-taps[1],taps[1],
                                                 -taps[2],taps[2]),strict=True))%P==0 for row in check)
    proof,early,survivors=scan(eq)
    path=HERE/"order3_proof.npy"
    np.save(path,proof,allow_pickle=False)
    print("equations",len(eq),"early",early,"survivors",len(survivors),survivors[:10],flush=True)
    files=(src,coords,HERE/"ORDER3_PLAN.md",HERE/"run.py",Path(__file__),path)
    payload=dict(eq=eq.tolist(),early=early,survivors=survivors,
                 plant=dict(q=q,taps=taps,rows=fixture),
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in files})
    (HERE/"order3_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
