import itertools
import json
import random
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def recover(neighbors,n):
    assert len(neighbors)==n*(n-1)//2
    assert all(len(s)==2*(n-2) and a not in s for a,s in neighbors.items())
    assert all(a in neighbors[b] for a,s in neighbors.items() for b in s)
    stars=set()
    for a,s in neighbors.items():
        for b in s:
            common=s&neighbors[b]
            assert len(common)==n-2
            isolated={x for x in common if not neighbors[x]&common}
            assert len(isolated)==1
            clique=common-isolated
            assert len(clique)==n-3
            assert all(y in neighbors[x] for x,y in itertools.combinations(clique,2))
            stars.add(frozenset(clique|{a,b}))
    stars=sorted(stars,key=lambda s:tuple(sorted(s)))
    assert len(stars)==n and all(len(s)==n-1 for s in stars)
    edges={a:tuple(i for i,s in enumerate(stars) if a in s) for a in neighbors}
    assert sorted(edges.values())==list(itertools.combinations(range(n),2))
    assert all((bool(set(edges[a])&set(edges[b])))==(b in neighbors[a])
               for a,b in itertools.combinations(neighbors,2))
    return edges,stars

def relative(edges,m,n):
    domains=[set(range(n)) for _ in range(n)]
    for a,b in m:
        for vertex in edges[a]:
            domains[vertex]&=set(edges[b])
    owner={}
    def augment(a,seen):
        for b in sorted(domains[a]):
            if b in seen:
                continue
            seen.add(b)
            if b not in owner or augment(owner[b],seen):
                owner[b]=a
                return True
        return False
    assert all(augment(a,set()) for a in sorted(range(n),key=lambda a:len(domains[a])))
    perm=[-1]*n
    for b,a in owner.items():
        perm[a]=b
    assert sorted(perm)==list(range(n))
    assert all(tuple(sorted(perm[v] for v in edges[a]))==edges[b] for a,b in m)
    return perm

def examine(truth,maps,n):
    neighbors={a:{b for b,p in truth.items() if b!=a and set(edge)&set(p)} for a,edge in truth.items()}
    edges,stars=recover(neighbors,n)
    # Each recovered star must be exactly the incident eyes of a true vertex.
    original=[{a for a,p in truth.items() if i in p} for i in range(n)]
    rename={}
    for i,s in enumerate(stars):
        assert set(s) in original
        rename[original.index(set(s))]=i
    assert len(rename)==n
    assert all(tuple(sorted(rename[v] for v in truth[a]))==p for a,p in edges.items())
    permutations=[relative(edges,m,n) for m in maps]
    return dict(edges=sorted(edges.items()),stars=[sorted(s) for s in stars],permutations=permutations)

def main():
    synthetic=[]
    for n in range(5,14):
        for j in range(3):
            seed=613900+10*n+j
            rng=random.Random(seed)
            pairs=list(itertools.combinations(range(n),2))
            labels=list(range(len(pairs)));rng.shuffle(labels)
            truth=dict(zip(labels,pairs))
            inverse={p:a for a,p in truth.items()}
            maps=[]
            for _ in range(4):
                perm=list(range(n));rng.shuffle(perm)
                source=rng.sample(labels,max(2,len(labels)//3))
                maps.append([(a,inverse[tuple(sorted(perm[v] for v in truth[a]))]) for a in source])
            fit=examine(truth,maps,n)
            synthetic.append(dict(n=n,seed=seed,truth=sorted(truth.items()),maps=maps,fit=fit))
    source=HERE/'intersection.json'
    result=json.loads(source.read_bytes())
    plants=[]
    for p in result['positives']:
        truth={a:edge for a,edge in enumerate(p['truth']['edges']) if edge is not None}
        plants.append(dict(seed=p['seed'],fit=examine(truth,p['maps'],13)))
    paths=[source,HERE/'GRAPH_PLAN.md',Path(__file__),ROOT/'data/corpus.json']
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                synthetic=synthetic,plants=plants,known_relation_only=True,actual_fits=0)
    (HERE/'graph.json').write_text(json.dumps(output,indent=2)+'\n')
    print('PASS:27 fresh graphs and failed plant reconstruct from supplied relations; zero target fits')

if __name__=='__main__':
    main()
