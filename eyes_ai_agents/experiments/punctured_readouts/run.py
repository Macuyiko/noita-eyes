import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34),('E1',33,'W1',33,17)]


def factors(n,lower=2):
    yield (n,)
    for k in range(lower,n):
        if n%k==0 and k<=n//k:
            for tail in factors(n//k,k):
                if tail[0]>=k:
                    yield (k,)+tail


def orbits(size,generators):
    todo=set(range(size));result=[]
    while todo:
        found={min(todo)};stack=list(found)
        while stack:
            x=stack.pop()
            for g in generators:
                y=g[x]
                if y not in found:
                    found.add(y);stack.append(y)
        todo-=found;result.append(sorted(found))
    return result


def product(dims):
    states=list(itertools.product(*(range(n) for n in dims)));index={x:i for i,x in enumerate(states)}
    generators=[]
    for axis,n in enumerate(dims):
        for value in range(1,n-1):
            perm=[]
            for state in states:
                out=list(state)
                if out[axis] in (value,value+1):
                    out[axis]=2*value+1-out[axis]
                perm.append(index[tuple(out)])
            generators.append(perm)
    for a,b in itertools.combinations(range(len(dims)),2):
        if dims[a]==dims[b]:
            perm=[]
            for state in states:
                out=list(state);out[a],out[b]=out[b],out[a];perm.append(index[tuple(out)])
            generators.append(perm)
    groups=orbits(len(states),generators)
    assert [0] in groups
    sizes=sorted(len(g) for g in groups if g!=[0])
    return dict(dimensions=dims,orbit_sizes=sizes,max_orbit=max(sizes),generators=len(generators))


def triples():
    states=list(itertools.combinations(range(9),3));index={x:i for i,x in enumerate(states)}
    generators=[]
    for a,b in [(0,1),(1,2)]+[(i,i+1) for i in range(3,8)]:
        generators.append([index[tuple(sorted(b if x==a else a if x==b else x for x in t))] for t in states])
    groups=orbits(84,generators);assert [0] in groups
    sizes=sorted(len(g) for g in groups if g!=[0])
    return dict(orbit_sizes=sizes,max_orbit=max(sizes))


def components(full,mask):
    parent=list(range(83));forest=[]
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for k,(a,s,b,t,n) in enumerate(WINDOWS):
        if not mask&(1<<k):
            continue
        edges=[(full[a][s+i],full[b][t+i]) for i in range(1,n)]
        m=dict(edges);assert all(m[x]==y for x,y in edges) and len(set(m.values()))==len(m)
        for i,(x,y) in enumerate(edges,1):
            r,q=root(x),root(y)
            if r!=q:
                parent[r]=q;forest.append(dict(window=k,offset=i,left=x,right=y))
    groups={}
    for x in range(83):
        groups.setdefault(root(x),[]).append(x)
    largest=max(groups.values(),key=lambda g:(len(g),[-x for x in g]));selected=set(largest)
    return dict(mask=mask,component=largest,forest=[e for e in forest if e['left'] in selected],size=len(largest))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    factorizations=sorted(set(p for p in factors(84) if len(p)>1));assert len(factorizations)<=100
    products=[product(p) for p in factorizations];triple=triples()
    observed=[components(full,m) for m in range(1,16)]
    print('product capacities',[(p['dimensions'],p['max_orbit']) for p in products],flush=True)
    print('triple',triple,'observed',[(o['mask'],o['size']) for o in observed],flush=True)
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    d=dict(hashes=hashes,windows=WINDOWS,products=products,triples=triple,observed=observed,
           boundary=dict(capacity=66,positive_component=66,negative_component=67))
    (HERE/'result.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
