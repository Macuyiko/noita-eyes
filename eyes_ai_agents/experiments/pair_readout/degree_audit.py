import itertools
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def accepts(maps,total,included,edges,large,degree):
    included=set(included);edges={frozenset(p) for p in edges}
    if not set(large)<=included<=set(range(total)):
        return False
    if any(len(p)!=2 or not p<=included for p in edges):
        return False
    for a in range(total):
        if sum(a in p for p in edges)!=(degree if a in included else 0):
            return False
    for m in maps:
        for a,b in m:
            if (a in included)!=(b in included):
                return False
        for (a,b),(c,d) in itertools.combinations(m,2):
            if (frozenset((a,c)) in edges)!=(frozenset((b,d)) in edges):
                return False
    return True

def exhaustive(maps,total,large):
    for included in itertools.combinations(range(total),6):
        if not set(large)<=set(included):
            continue
        universe=list(itertools.combinations(included,2))
        for edges in itertools.combinations(universe,12):
            if accepts(maps,total,included,edges,large,4):
                return True
    return False

def inspect(maps,total,large,fit):
    included=fit['included'];edges=fit['relation_edges']
    assert len(included)==78 and len(edges)==858
    assert accepts(maps,total,included,edges,large,22)
    neighbors={a:{b for pair in edges if a in pair for b in pair if b!=a} for a in included}
    hist=[Counter(),Counter()];witness=None
    for a,b in itertools.combinations(included,2):
        adjacent=b in neighbors[a]
        common=sorted(neighbors[a]&neighbors[b])
        hist[adjacent][len(common)]+=1
        if witness is None and len(common)!=(11 if adjacent else 4):
            witness=dict(a=a,b=b,adjacent=adjacent,common=common,expected=11 if adjacent else 4)
    assert [sorted(c.items()) for c in hist]==[list(map(tuple,h)) for h in fit['common_neighbor_histograms']]
    assert witness is not None and not fit['card_graph']
    return witness

def main():
    source=HERE/'degree.json'
    result=json.loads(source.read_bytes())
    assert all(digest(ROOT/path)==h for path,h in result['hashes'].items())
    assert result['gate'] and len(result['plants'])==3 and len(result['tiny'])==32
    for t in result['tiny']:
        assert exhaustive(t['maps'],t['total'],t['large'])==t['expected']
    plants=[]
    for p in result['plants']:
        truth=p['truth']['edges']
        true_included=[a for a,edge in enumerate(truth) if edge is not None]
        true_relation=[(a,b) for a,b in itertools.combinations(true_included,2) if set(truth[a])&set(truth[b])]
        assert accepts(p['maps'],83,true_included,true_relation,p['large'],22)
        plants.append(dict(seed=p['seed'],non_card_witness=inspect(p['maps'],83,p['large'],p['fit'])))
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    actual=[]
    for r in result['results']:
        for m,(left,right) in zip(r['maps'],r['coordinates'],strict=True):
            assert dict(m)==dict((rows[a][i],rows[b][j]) for (a,i),(b,j) in zip(left,right,strict=True))
        actual.append(dict(full=r['full'],non_card_witness=inspect(r['maps'],83,r['large'],r['fit'])))
    paths=[source,HERE/'DEGREE_PLAN.md',HERE/'degree.py',Path(__file__),ROOT/'data/corpus.json']
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                tiny_oracles=32,plants=plants,actual=actual)
    (HERE/'degree_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print('PASS:32 exhaustive graph oracles; three plants; two necessary target graphs; five explicit non-card witnesses')

if __name__=='__main__':
    main()
