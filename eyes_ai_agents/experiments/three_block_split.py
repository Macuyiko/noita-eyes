"""Three blocks of 27 plus a pair, allowing one independently framed mismatch."""
import hashlib
import itertools
import json
from pathlib import Path
import random

import numpy as np
from numba import njit

WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
PERMS=np.array([list(p)+[3] for p in itertools.permutations(range(3))])


@njit
def pack(options,colors,counts,comp,remaining,choices):
    if comp==len(options):return True
    for root in range(4):
        if not options[comp,root]:continue
        cost=counts[comp,root]
        if np.any(cost>remaining):continue
        choices[comp]=root
        if pack(options,colors,counts,comp+1,remaining-cost,choices):return True
    return False


@njit
def enumerate_actions(edges,component,ncomp,isolated,nmoves,perms):
    colors=np.empty((4,83),dtype=np.int64)
    count=np.zeros((ncomp,4,4),dtype=np.int64)
    ok=np.ones((ncomp,4),dtype=np.bool_)
    choices=np.zeros(ncomp,dtype=np.int64)
    for code in range(6**nmoves):
        q=np.empty((nmoves,4),dtype=np.int64)
        inv=np.empty_like(q)
        n=code
        for j in range(nmoves):
            q[j]=perms[n%6];n//=6
            for z in range(4):inv[j,q[j,z]]=z
        colors.fill(-1);count.fill(0);ok.fill(True)
        for x,y,j in edges:
            c=component[x]
            for r in range(4):
                if not ok[c,r]:continue
                if colors[r,x]<0 and colors[r,y]<0:colors[r,x]=r
                if colors[r,x]<0:colors[r,x]=inv[j,colors[r,y]]
                target=q[j,colors[r,x]]
                if colors[r,y]>=0 and colors[r,y]!=target:ok[c,r]=False
                colors[r,y]=target
            if not np.any(ok[c]):break
        else:
            for x in range(83):
                c=component[x]
                if c>=0:
                    for r in range(4):
                        if ok[c,r]:count[c,r,colors[r,x]]+=1
            if pack(ok,colors,count,0,np.array([27,27,27,2]),choices):
                partition=np.full(83,-1)
                room=np.array([27,27,27,2])
                for x in range(83):
                    c=component[x]
                    if c>=0:
                        partition[x]=colors[choices[c],x];room[partition[x]]-=1
                for x in isolated:
                    b=np.where(room>0)[0][0];room[b]-=1;partition[x]=b
                return code,q,partition
    return -1,np.empty((0,4),dtype=np.int64),np.empty(0,dtype=np.int64)


def solve(maps):
    adj=[[] for _ in range(83)]
    for j,m in enumerate(maps):
        for x,y in set(m):
            edge=(x,y,j)
            adj[x].append(edge);adj[y].append(edge)
    comp=np.full(83,-1);order=[];seen=set();nc=0
    for root in range(83):
        if comp[root]>=0 or not adj[root]:continue
        stack=[root];comp[root]=nc
        while stack:
            x=stack.pop()
            for edge in adj[x]:
                if edge in seen:continue
                seen.add(edge);order.append(edge)
                a,b,j=edge;y=b if x==a else a
                if comp[y]<0:comp[y]=nc;stack.append(y)
        nc+=1
    code,q,b=enumerate_actions(np.array(order),comp,nc,np.flatnonzero(comp<0),len(maps),PERMS)
    if code<0:return None
    assert np.bincount(b).tolist()==[27,27,27,2]
    for j,m in enumerate(maps):
        assert len(dict(m))==len(set(y for x,y in m))==len(set(m))
        assert all(q[j,b[x]]==b[y] for x,y in m)
    return dict(blocks=b.tolist(),moves=q.tolist())


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    base=[list(zip(rows[a][s:e],rows[b][t:t+e-s])) for a,s,e,b,t in WINDOWS]
    rng=random.Random(1631)
    controls=[]
    for j in range(4):
        order=rng.sample(range(83),83)
        blocks=[order[:27],order[27:54],order[54:81],order[81:]]
        sample=base.copy();split=len(base[j])//2
        sample[j:j+1]=[base[j][:split],base[j][split+1:]]
        maps=[];keys=[]
        for pairs in sample:
            q=rng.sample(range(3),3)+[3]
            perm={}
            for a,b in enumerate(q):perm.update(zip(blocks[a],rng.sample(blocks[b],len(blocks[b]))))
            maps.append([(x,perm[x]) for x,y in pairs]);keys.append(perm)
        assert solve(maps) is not None
        controls.append(hashlib.sha256(json.dumps([blocks,keys]).encode()).hexdigest())
    subsets = {}
    for size in range(1,5):
        for chosen in itertools.combinations(range(4),size):
            subsets[str(chosen)]=solve([base[k] for k in chosen])
    print("Infeasible subsets", [k for k,v in subsets.items() if v is None],flush=True)
    assert subsets[str((0,1,2,3))] is None
    weak=[]
    for j in range(3):
        cases=[]
        for t in range(len(base[j])):
            maps=base[:3];maps[j:j+1]=[base[j][:t],base[j][t+1:]]
            cases.append(solve(maps))
        weak.append(cases)
        print("Without stutter",j,[WINDOWS[j][1]+k for k,x in enumerate(cases) if x],flush=True)
    two=[]
    for j,k in itertools.combinations(range(3),2):
        for f,g in itertools.product((.5,.25,.75),repeat=2):
            cuts={j:int(len(base[j])*f),k:int(len(base[k])*g)}
            maps=[]
            for h,pairs in enumerate(base[:3]):
                if h in cuts:
                    t=cuts[h];maps.extend([pairs[:t],pairs[t+1:]])
                else:maps.append(pairs)
            witness=solve(maps)
            two.append(dict(cuts=cuts,witness=witness))
            if witness is not None:break
    print("Two-mismatch witnesses", [r["cuts"] for r in two if r["witness"]],flush=True)
    results=[]
    for j,passage in enumerate(base):
        cases=[]
        for t in range(len(passage)):
            maps=base.copy();maps[j:j+1]=[passage[:t],passage[t+1:]]
            cases.append(solve(maps))
        print(j,[WINDOWS[j][1]+k for k,x in enumerate(cases) if x],flush=True)
        results.append(cases)
    here.joinpath('three_block_split.json').write_text(json.dumps(dict(windows=WINDOWS,coordinates='raw0 half-open',controls=controls,
        fits=results,without_stutter=weak,two=two,subsets=subsets,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (corpus,Path(__file__))})))

if __name__=='__main__':main()



