"""Batch two marked-card reachability through the shared-cut prefix tree."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from naugam_relative_cuts import domains, match, plant, trie


def prepare(rows,cuts,n,d,s,k):
    tree=trie(rows)
    edges=[]
    hs=[]
    count=1
    def visit(node,parent):
        nonlocal count
        for c,(ids,child) in node.items():
            idx=count
            count+=1
            visit(child,idx)
            h=tuple(x for x in range(n) if all((x+cuts[i])%n<k for i in ids))
            if h not in hs:
                hs.append(h)
            edges.append((parent,idx,c,hs.index(h)))
    visit(tree,0)
    dummy=n*n
    tables=np.full((len(hs),5,dummy+1),dummy,np.int32)
    for z,heads in enumerate(hs):
        H=set(heads)
        for x in range(n):
            for y in range(n):
                if x==y:
                    continue
                state=x*n+y
                def successor(h):
                    def image(a):
                        if a==h: return (a+d+s)%n
                        if a==(h+d)%n: return (a-d+s)%n
                        return (a+s)%n
                    return image(x)*n+image(y)
                if x in H: tables[z,0,state]=successor(x)
                if y in H: tables[z,1,state]=successor(y)
                px,py=(x-d)%n,(y-d)%n
                if px in H and px!=y: tables[z,2,state]=successor(px)
                if py in H and py!=x: tables[z,3,state]=successor(py)
                if H-{x,y,px,py}: tables[z,4,state]=((x+s)%n)*n+(y+s)%n
    return np.array(edges),tables


@njit
def batch(edges,tables,first,second):
    size=tables.shape[2]
    dp=np.full((len(edges)+1,size),np.uint64(0xffffffffffffffff),dtype=np.uint64)
    dp[:,size-1]=0
    for p,ch,c,z in edges:
        masks=tables[z]
        a,b=first[c],second[c]
        other=~(a|b)
        for j in range(size-1):
            v=dp[ch,masks[0,j]] & a
            v|=dp[ch,masks[1,j]] & b
            v|=(dp[ch,masks[2,j]]|dp[ch,masks[3,j]]|dp[ch,masks[4,j]]) & other
            dp[p,j]&=v
    return dp[0,:size-1]


def groups(rows,cuts,pairs,n=83,d=33,s=8,k=41):
    edges,tables=prepare(rows,cuts,n,d,s,k)
    for start in range(0,len(pairs),64):
        subset=pairs[start:start+64]
        first=np.zeros(n,dtype=np.uint64)
        second=first.copy()
        for i,(a,b) in enumerate(subset):
            bit=np.uint64(1<<i)
            first[a]|=bit
            second[b]|=bit
        out=batch(edges,tables,first,second).reshape(n,n)
        for i,pair in enumerate(subset):
            yield pair,(out & np.uint64(1<<i))!=0


def prune(sets,rules):
    changed=True
    while changed:
        changed=False
        for (a,b),matrix in rules:
            for x,y,rel in ((a,b,matrix),(b,a,matrix.T)):
                new=sets[x] & rel[:,sets[y]].any(axis=1)
                if not new.any():
                    return False
                if not np.array_equal(new,sets[x]):
                    sets[x]=new
                    changed=True
    asbits=[int.from_bytes(np.packbits(v,bitorder='little').tobytes(),'little') for v in sets]
    return match(asbits,len(sets))


if __name__=='__main__':
    src=Path(__file__).resolve().parents[1]/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    cuts=[25*(h-headers[0])%83 for h in headers]
    rng=random.Random(1968001)
    positive,key=plant(rows,cuts,83,33,8,41,rng)
    allpairs=list(combinations(range(83),2))
    for (a,b),matrix in groups(positive,cuts,rng.sample(allpairs,128)):
        assert matrix[key.index(a),key.index(b)]
    ds=domains(trie(rows),cuts,83,33,8,41)
    ordered=sorted(allpairs,key=lambda ab:ds[ab[0]].bit_count()*ds[ab[1]].bit_count())
    sets=np.array([[bool(mask & (1<<j)) for j in range(83)] for mask in ds])
    rules=[]
    contradiction=None
    for pair,matrix in groups(rows,cuts,ordered):
        rules.append((pair,matrix))
        if not (matrix & sets[pair[0]][:,None] & sets[pair[1]][None,:]).any():
            contradiction=dict(kind='empty pair',pair=pair)
            break
        if len(rules)%64==0 and not prune(sets,rules):
            contradiction=dict(kind='pair propagation or matching',pair=pair)
            break
    if contradiction is None and not prune(sets,rules):
        contradiction=dict(kind='final propagation or matching')
    print(len(rules),contradiction,sorted(sets.sum(axis=1))[:8],flush=True)
    paths=(src,Path(__file__),Path(__file__).with_name('naugam_relative_cuts.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cuts=cuts,examined=len(rules),
        contradiction=contradiction,root_sizes=sets.sum(axis=1).tolist(),plant_hash=sha256(bytes(key)).hexdigest(),
        coordinates='All raw[1,end), external first symbol as numeric header, 25 times header cuts; common unknown root, no plaintext ties.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
