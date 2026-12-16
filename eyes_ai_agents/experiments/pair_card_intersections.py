"""Propagate pair-intersection constraints under partial ciphertext relabelings."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import random
import networkx as nx


def edge(x,y):
    return tuple(sorted((x,y)))


def bijection(left,right):
    m = dict(zip(left,right,strict=True))
    assert len(set(m.values())) == len(m) and all(m[x]==y for x,y in zip(left,right))
    return m


def evaluate(maps):
    # A moved symbol cannot be one of the static auxiliary outputs.
    moved = {k for m in maps for x,y in m.items() if x!=y for k in (x,y)}
    g = nx.Graph()
    for m in maps:
        for x,y in combinations(m,2):
            g.add_edge(edge(x,y),edge(m[x],m[y]))
    disjoint = nx.Graph()
    records = []
    for component in nx.connected_components(g):
        h = nx.Graph()
        h.add_edges_from((x,y) for x,y in component if x in moved and y in moved)
        if not h:continue
        # A pair in K13 touches exactly 22 others. More than 22 neighbors
        # forced to share one intersection bit makes the whole class disjoint.
        center,degree = max(h.degree(),key=lambda z:z[1])
        if degree>22:
            disjoint.add_edges_from(h.edges())
            records.append(dict(center=center,neighbors=sorted(h[center])))
    clique = []
    for c in nx.find_cliques(disjoint):
        if len(c)>len(clique):
            clique=sorted(c)
        if len(c)>=7:break
    return dict(moved=len(moved),components=sorted(map(len,nx.connected_components(g)),reverse=True)[:5],
                forced_disjoint=disjoint.number_of_edges(),clique=clique,stars=records)


def main():
    src=Path('data/corpus.json')
    p=json.loads(src.read_bytes())['full']
    a,b,c,d=[p[m][i:i+23] for m,i in [('W1',34),('W1',64),('E2',39),('E2',74)]]
    blocks=[bijection(a,x) for x in (b,c,d)]
    west=[bijection(p['E5'][i:i+33],p['W4'][j:j+33]) for i,j in [(33,34),(66,68)]]
    # Include implied maps among all four copies; partial edges can be
    # composed via the anchor, so this does not add a plaintext assumption.
    blocks.extend(bijection(x,y) for x,y in combinations([b,c,d],2))
    rng=random.Random(2033)
    pairs=list(combinations(range(13),2))
    for rep in range(12):
        maps=[]
        for _ in range(5):
            perm=rng.sample(range(13),13)
            sample=rng.sample(range(78),rng.randrange(18,42))
            maps.append({i:pairs.index(edge(perm[pairs[i][0]],perm[pairs[i][1]])) for i in sample})
        result=evaluate(maps)
        assert len(result['clique'])<=6
        for star in result['stars']:
            assert all(set(pairs[star['center']]).isdisjoint(pairs[n]) for n in star['neighbors'])
    reports={k:evaluate(v) for k,v in [('four',blocks),('west',west),('joint',blocks+west)]}
    print([(k,v['components'],v['forced_disjoint'],v['clique']) for k,v in reports.items()])
    out=dict(reports=reports,plant_seed=2033,plants=12,scope='Raw0. W1[34:57),[64:87), E2[39:62),[74:97); E5[33:66),[66:99) against W4[34:67),[68:101). All exposed. 78 edge labels plus five pointwise fixed labels.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))


if __name__=='__main__':
    main()
