import importlib.util
import itertools
import json
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_pair_audit',HERE/'audit.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
ROOT=base.ROOT

def relation_check(maps,edges,n):
    neighbor={}
    for a,b in itertools.combinations(range(len(edges)),2):
        neighbor[a,b]=bool(edges[a] is not None and edges[b] is not None and set(edges[a])&set(edges[b]))
    for a,edge in enumerate(edges):
        degree=sum(value for pair,value in neighbor.items() if a in pair)
        assert degree==(2*(n-2) if edge is not None else 0)
    for m in maps:
        for (a,b),(c,d) in itertools.combinations(m,2):
            assert neighbor[tuple(sorted((a,c)))]==neighbor[tuple(sorted((b,d)))]

def main():
    source=HERE/'intersection.json'
    result=json.loads(source.read_bytes())
    assert all(base.digest(ROOT/path)==h for path,h in result['hashes'].items())
    for r in result['tiny']:
        expected=base.oracle(r['maps'])
        assert expected==r['expected']
        assert r['fit']['status']==('OPTIMAL' if expected else 'INFEASIBLE')
        if 'edges' in r['fit']:
            base.check(r['maps'],r['fit']['edges'],r['fit']['permutations'],4)
            relation_check(r['maps'],r['fit']['edges'],4)
    for plant in result['positives']:
        truth=plant['truth']
        base.check(plant['maps'],truth['edges'],truth['permutations'],13)
        relation_check(plant['maps'],truth['edges'],13)
        rng=random.Random(plant['seed'])
        labels=list(range(83));rng.shuffle(labels)
        pairs=list(itertools.combinations(range(13),2));indices={p:i for i,p in enumerate(pairs)}
        expected=[None]*83
        for i,p in enumerate(pairs):
            expected[labels[i]]=list(p)
        assert expected==truth['edges']
        for m,p in zip(plant['maps'],truth['permutations'],strict=True):
            perm=list(range(13));rng.shuffle(perm)
            assert perm==p
            chosen=rng.sample(range(78),len(m))
            edges=[[labels[i],labels[indices[tuple(sorted(perm[x] for x in pairs[i]))]]] for i in chosen]
            assert edges==m
        if 'edges' in plant['fit']:
            fit=plant['fit']
            base.check(plant['maps'],fit['edges'],fit['permutations'],13)
            relation_check(plant['maps'],fit['edges'],13)
    if not result['gate']:
        assert not result['results']
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    for r in result['results']:
        for m,(left,right) in zip(r['maps'],r['coordinates'],strict=True):
            assert dict(m)==dict((rows[a][i],rows[b][j]) for (a,i),(b,j) in zip(left,right,strict=True))
        if 'edges' in r['fit']:
            fit=r['fit']
            base.check(r['maps'],fit['edges'],fit['permutations'],13)
            relation_check(r['maps'],fit['edges'],13)
    files=[source,HERE/'INTERSECTION_PLAN.md',HERE/'intersection.py',HERE/'audit.py',Path(__file__),corpus]
    output=dict(hashes={str(p.relative_to(ROOT)):base.digest(p) for p in files},
                tiny=12,plants=len(result['positives']),actual_fits=len(result['results']),
                shared_card_relations=True,degree_checks=True)
    (HERE/'intersection_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='hashes'}))

if __name__=='__main__':
    main()
