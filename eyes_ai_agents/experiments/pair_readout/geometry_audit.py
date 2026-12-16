import importlib.util
import itertools
import json
import random
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('independent_pair_audit',HERE/'audit.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def common(edges,total):
    neighbors={a:set() for a in range(total)}
    for a,b in edges:
        neighbors[a].add(b);neighbors[b].add(a)
    return neighbors

def tiny_graph_embedding(maps,included,edges):
    universe=list(itertools.combinations(range(4),2))
    for assignment in itertools.permutations(universe):
        trial=dict(zip(sorted(included),assignment))
        if any(bool(set(trial[a])&set(trial[b]))!=((a,b) in edges)
               for a,b in itertools.combinations(sorted(included),2)):
            continue
        inverse={p:a for a,p in trial.items()}
        actions=[]
        for perm in itertools.permutations(range(4)):
            actions.append({a:inverse[tuple(sorted(perm[v] for v in pair))] for a,pair in trial.items()})
        if all(any(all(action[a]==b for a,b in m) for action in actions) for m in maps):
            return True
    return False

def inspect(maps,vertices,total,large,fit,truth=None):
    constrained=set()
    true_neighbors=None
    if truth is not None:
        true_labels={i for i,e in enumerate(truth['edges']) if e is not None}
        true_edges=[(a,b) for a,b in itertools.combinations(true_labels,2)
                    if set(truth['edges'][a])&set(truth['edges'][b])]
        true_neighbors=common(true_edges,total)
    for item in fit['trace']:
        assert item['constraints_before']==len(constrained)
        if 'relation_edges' not in item:
            continue
        included=set(item['included']);edges={tuple(p) for p in item['relation_edges']}
        assert len(included)==vertices*(vertices-1)//2 and set(large)<=included
        neighbors=common(edges,total)
        assert all(len(neighbors[a])==(2*(vertices-2) if a in included else 0) for a in range(total))
        for m in maps:
            for a,b in m:
                assert (a in included)==(b in included)
            for (a,b),(c,d) in itertools.combinations(m,2):
                assert ((min(a,c),max(a,c)) in edges)==((min(b,d),max(b,d)) in edges)
        for a,b in constrained:
            expected=4*(a in included and b in included)+(vertices-6)*((a,b) in edges)
            assert len(neighbors[a]&neighbors[b])==expected
        violations=[]
        for a,b in itertools.combinations(sorted(included),2):
            expected=vertices-2 if b in neighbors[a] else 4
            actual=len(neighbors[a]&neighbors[b])
            if actual!=expected:
                violations.append((abs(actual-expected),a,b))
        assert len(violations)==item['violations']
        if item.get('no_good') and vertices==4:
            assert not tiny_graph_embedding(maps,included,edges)
        if 'added_pairs' in item:
            expected=[(a,b) for _,a,b in sorted(violations,key=lambda t:(-t[0],t[1],t[2]))[:128]]
            assert list(map(tuple,item['added_pairs']))==expected
            assert not constrained.intersection(expected)
            if truth is not None:
                for a,b in expected:
                    common_count=len(true_neighbors[a]&true_neighbors[b])
                    law=4*(a in true_labels and b in true_labels)+(vertices-6)*(b in true_neighbors[a])
                    assert common_count==law
            constrained.update(expected)
    assert len(constrained)==fit['common_pair_constraints']
    if 'edges' in fit:
        base.check(maps,fit['edges'],fit['permutations'],vertices)
    return len(constrained)

def main():
    source=HERE/'geometry.json'
    result=json.loads(source.read_bytes())
    assert all(digest(ROOT/path)==expected for path,expected in result['hashes'].items())
    for t in result['tiny']:
        assert base.oracle(t['maps'])==t['expected']
        assert t['fit']['status']==('COMPATIBLE' if t['expected'] else 'INFEASIBLE')
        inspect(t['maps'],4,6,list(range(6)),t['fit'])
    audits=[]
    for p in result['plants']:
        truth=p['truth'];base.check(p['maps'],truth['edges'],truth['permutations'],13)
        rng=random.Random(p['seed'])
        labels=list(range(83));rng.shuffle(labels)
        pairs=list(itertools.combinations(range(13),2));index={e:i for i,e in enumerate(pairs)}
        expected=[None]*83
        for i,pair in enumerate(pairs):
            expected[labels[i]]=list(pair)
        assert expected==truth['edges']
        for m,perm in zip(p['maps'],truth['permutations'],strict=True):
            generated=list(range(13));rng.shuffle(generated);assert generated==perm
            choices=rng.sample(range(78),len(m))
            expected=[[labels[i],labels[index[tuple(sorted(perm[v] for v in pairs[i]))]]] for i in choices]
            assert expected==m
        cuts=inspect(p['maps'],13,83,p['large'],p['fit'],truth)
        audits.append(dict(seed=p['seed'],valid_common_pair_cuts=cuts,status=p['fit']['status']))
    if not result['gate']:
        assert not result['results']
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    for r in result['results']:
        for m,(left,right) in zip(r['maps'],r['coordinates'],strict=True):
            assert dict(m)==dict((rows[a][i],rows[b][j]) for (a,i),(b,j) in zip(left,right,strict=True))
        inspect(r['maps'],13,83,r['large'],r['fit'])
    paths=[source,HERE/'GEOMETRY_PLAN.md',HERE/'geometry.py',HERE/'audit.py',Path(__file__),ROOT/'data/corpus.json']
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                tiny_oracles=12,plants=audits,actual_fits=len(result['results']))
    (HERE/'geometry_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='hashes'}))

if __name__=='__main__':
    main()
