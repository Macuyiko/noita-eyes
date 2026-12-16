"""Independent standard-library fixture and canonicalization audit."""
import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def check(maps,edges,perms,n):
    actual=[tuple(e) for e in edges if e is not None]
    assert sorted(actual)==list(itertools.combinations(range(n),2))
    for m,p in zip(maps,perms,strict=True):
        assert sorted(p)==list(range(n))
        for a,b in m:
            assert (edges[a] is None)==(edges[b] is None)
            if edges[a] is not None:
                assert tuple(sorted(p[x] for x in edges[a]))==tuple(edges[b])

def oracle(maps):
    universe=list(itertools.combinations(range(4),2))
    # No producer gauge restriction: enumerate all720 labelings.
    for edges in itertools.permutations(universe):
        inverse={edge:i for i,edge in enumerate(edges)}
        possible=[]
        for p in itertools.permutations(range(4)):
            possible.append([inverse[tuple(sorted(p[x] for x in e))] for e in edges])
        if all(any(all(p[a]==b for a,b in m) for p in possible) for m in maps):
            return True
    return False

def main():
    paths=[HERE/'result.json',HERE/'canonical.json']
    results=[json.loads(p.read_bytes()) for p in paths]
    for result in results:
        assert not result['gate'] and not result['results']
        assert len(result['positives'])==1
        assert all(digest(ROOT/path)==h for path,h in result['hashes'].items())
        for t in result['tiny']:
            expected=oracle(t['maps'])
            assert expected==t['expected']
            assert t['fit']['status']==('OPTIMAL' if expected else 'INFEASIBLE')
        plant=result['positives'][0]
        assert plant['fit']['status']=='UNKNOWN'
        truth=plant['truth']
        check(plant['maps'],truth['edges'],truth['permutations'],13)
        # Regenerate the full plant independently from its declared seed.
        rng=random.Random(plant['seed'])
        labels=list(range(83));rng.shuffle(labels)
        pairs=list(itertools.combinations(range(13),2));index={e:i for i,e in enumerate(pairs)}
        for m,p in zip(plant['maps'],truth['permutations'],strict=True):
            perm=list(range(13));rng.shuffle(perm)
            assert perm==p
            selected=rng.sample(range(78),len(m))
            assert m==[[labels[i],labels[index[tuple(sorted(perm[x] for x in pairs[i]))]]] for i in selected]
        # Independently construct the canonical representative of the known key.
        large=plant['large'];order=large+[i for i in range(83) if i not in large]
        rename={}
        edges=[None]*83
        for i in order:
            if truth['edges'][i] is None:
                continue
            for x in truth['edges'][i]:
                if x not in rename:
                    rename[x]=len(rename)
            edges[i]=sorted(rename[x] for x in truth['edges'][i])
        inverse={v:k for k,v in rename.items()}
        permutations=[[rename[p[inverse[i]]] for i in range(13)] for p in truth['permutations']]
        check(plant['maps'],edges,permutations,13)
        previous=-1
        for i in order:
            if edges[i] is None:
                continue
            for x in edges[i]:
                assert x<=previous+1
                previous=max(previous,x)
        assert previous==12
    source=ROOT/'data/corpus.json'
    assert sum(map(len,json.loads(source.read_bytes())['full'].values()))==1036
    receipts=[*paths,HERE/'run.py',HERE/'canonical.py',HERE/'PLAN.md',HERE/'CANONICAL_PLAN.md',Path(__file__),source]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in receipts},
                physical_plants=2,tiny_oracles=12,canonical_truth_representatives=2,
                actual_fits=0,gate_failed=True)
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print('PASS: 12 full-label tiny oracles; two physical plants; canonical representatives; exact hashes; zero target fits')

if __name__=='__main__':
    main()
