import collections
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def sizes(dims):
    # A coordinate is either zero or nonzero. Equal axes can exchange these statuses.
    multiplicities=collections.Counter(dims)
    group_sizes=[]
    for d,m in sorted(multiplicities.items()):
        group_sizes.append([math.comb(m,k)*(d-1)**k for k in range(m+1)])
    answer=[math.prod(x) for x in itertools.product(*group_sizes)]
    answer.remove(1)  # Delete just the all-zero cell, not other singleton orbits.
    assert sum(answer)==math.prod(dims)-1
    return sorted(answer)


def groups(vertices,edges):
    graph={v:set() for v in vertices}
    for a,b in edges:
        graph[a].add(b);graph[b].add(a)
    remaining=set(vertices);out=[]
    while remaining:
        found=set();pending=[min(remaining)]
        while pending:
            v=pending.pop()
            if v not in found:
                found.add(v);pending.extend(graph[v]-found)
        remaining-=found;out.append(found)
    return out


def exhaustive_product(dims):
    states=list(itertools.product(*(range(d) for d in dims)));remaining=set(states);out=[]
    coordinate_perms=[[(0,)+p for p in itertools.permutations(range(1,d))] for d in dims]
    axis_perms=[p for p in itertools.permutations(range(len(dims)))
                if all(dims[i]==dims[p[i]] for i in range(len(dims)))]
    while remaining:
        state=min(remaining);images=set()
        for ps in itertools.product(*coordinate_perms):
            transformed=tuple(ps[i][state[i]] for i in range(len(dims)))
            for axes in axis_perms:
                images.add(tuple(transformed[a] for a in axes))
        assert images<=remaining
        remaining-=images
        if state!=tuple(0 for _ in dims):
            out.append(len(images))
    return sorted(out)


def triple_orbits():
    remaining=set(itertools.combinations(range(9),3));out=[]
    permutations=[a+b for a in itertools.permutations(range(3)) for b in itertools.permutations(range(3,9))]
    while remaining:
        triple=min(remaining)
        images={tuple(sorted(p[x] for x in triple)) for p in permutations}
        assert images<=remaining;remaining-=images
        if triple!=(0,1,2):
            out.append(len(images))
    return sorted(out)


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    divisors=[k for k in range(2,84) if 84%k==0]
    factorizations=sorted(p for length in range(2,7) for p in itertools.combinations_with_replacement(divisors,length) if math.prod(p)==84)
    assert [list(p) for p in factorizations]==[p['dimensions'] for p in d['products']]
    for p in d['products']:
        expected=sizes(p['dimensions'])
        assert p['orbit_sizes']==expected and p['max_orbit']==max(expected)
    assert max(p['max_orbit'] for p in d['products'])==66
    assert d['triples']['orbit_sizes']==triple_orbits()==sorted([math.comb(3,k)*math.comb(6,3-k) for k in range(3)])
    assert d['triples']['max_orbit']==45
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    edge_certificates=0
    for r in d['observed']:
        edges=[]
        for k,(a,s,b,t,n) in enumerate(d['windows']):
            if r['mask']&(1<<k):
                m={}
                for i in range(1,n):
                    x,y=full[a][s+i],full[b][t+i]
                    assert x not in m or m[x]==y;m[x]=y;edges.append((x,y))
                assert len(set(m.values()))==len(m)
        components=groups(range(83),edges);big=max(components,key=lambda g:(len(g),[-x for x in sorted(g)]))
        assert sorted(big)==r['component'] and len(big)==r['size']
        forest=[]
        for e in r['forest']:
            k=e['window'];i=e['offset'];a,s,b,t,n=d['windows'][k]
            assert r['mask']&(1<<k) and 1<=i<n
            assert full[a][s+i]==e['left'] and full[b][t+i]==e['right']
            forest.append((e['left'],e['right']));edge_certificates+=1
        assert len(forest)==len(big)-1 and len(groups(big,forest))==1
    main=next(r for r in d['observed'] if r['mask']==7)
    assert main['size']==68 and len(main['forest'])==67
    assert all(r['size']<=66 for r in d['observed'] if r['mask']!=7 and r['mask']!=15)
    tiny=0
    for length in (2,3):
        for dims in itertools.combinations_with_replacement(range(2,5),length):
            if math.prod(dims)<=36:
                assert sizes(dims)==exhaustive_product(dims);tiny+=1
    assert sizes((7,12))[-1]==66
    assert len(max(groups(range(66),[(i,i+1) for i in range(65)]),key=len))<=66
    assert len(max(groups(range(67),[(i,i+1) for i in range(66)]),key=len))>66
    report=dict(status='PASS',factorizations=len(factorizations),tiny_exhaustive_products=tiny,
                triple_stabilizer_permutations=4320,raw_forest_edges=edge_certificates,
                main_component=68,max_product_orbit=66,max_triple_orbit=45,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
