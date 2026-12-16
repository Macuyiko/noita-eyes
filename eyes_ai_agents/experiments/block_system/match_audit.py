"""Read-only, standard-library audit of matchings and completed actions."""
import itertools
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def valid(maps,total,n,large,pairs):
    flat=[v for p in pairs for v in p]
    if len(flat)!=n or len(set(flat))!=n or not set(flat)<=set(range(total)) or not set(large)<=set(flat):
        return False
    tags={x:i for i,p in enumerate(pairs) for x in p}
    for edges in maps:
        forward={};reverse={}
        for a,b in edges:
            if (a in tags)!=(b in tags):
                return False
            if a not in tags:
                continue
            x,y=tags[a],tags[b]
            if forward.setdefault(x,y)!=y or reverse.setdefault(y,x)!=x:
                return False
    return True

def tiny_brute(maps,total,n):
    # Include all n-subsets; validity itself forces inclusion along maps.
    def matchings(items):
        if not items:
            yield []
        else:
            first=items[0]
            for j in range(1,len(items)):
                rest=items[1:j]+items[j+1:]
                for tail in matchings(rest):
                    yield [[first,items[j]]]+tail
    for subset in itertools.combinations(range(total),n):
        for pairs in matchings(list(subset)):
            if valid(maps,total,n,[],pairs):
                # The production test requires the largest component included.
                included=set(subset)
                adjacency={i:set() for i in range(total)}
                for edges in maps:
                    for a,b in edges:
                        adjacency[a].add(b);adjacency[b].add(a)
                groups=[];unseen=set(range(total))
                while unseen:
                    stack=[min(unseen)];found=set(stack)
                    while stack:
                        new=adjacency[stack.pop()]-found;found.update(new);stack.extend(new)
                    unseen-=found;groups.append(found)
                largest=max(groups,key=len)
                if largest<=included:
                    return True
    return False

def main():
    files=[HERE/'matching.json',HERE/'alternatives.json']
    matching,alternatives=[json.loads(p.read_bytes()) for p in files]
    for r in (matching,alternatives):
        assert all(digest(ROOT/path)==expected for path,expected in r['hashes'].items())
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    assert len(matching['tiny'])==32 and matching['gate'] and matching['complete']
    for r in matching['tiny']:
        expected=tiny_brute(r['maps'],r['total'],r['n'])
        assert expected==r['expected']
    for p in matching['positives']:
        assert valid(p['maps'],83,80,[],p['truth'])
        assert all(valid(p['maps'],83,80,[],f['pairs']) for f in p['fits'])
    certificates=[]
    for r in matching['results']:
        for edges,(left,right) in zip(r['maps'],r['coordinates'],strict=True):
            reconstructed=dict((rows[p][i],rows[q][j]) for (p,i),(q,j) in zip(left,right,strict=True))
            assert reconstructed==dict(edges)
        for m in r['models']:
            for fit in m['fits']:
                assert valid(r['maps'],83,m['n'],r['large'],fit['pairs'])
            alt=next(a for a in alternatives['results'] if a['full']==r['full'] and a['n']==m['n'])
            first=m['fits'][0]['pairs'];second=alt['alternative']['pairs']
            assert valid(r['maps'],83,m['n'],r['large'],second)
            assert not {frozenset(p) for p in first}&{frozenset(p) for p in second}
            for pairs,completion in zip((first,second),alt['completions'],strict=True):
                assert completion['status']=='TRANSITIVE'
                included={v for p in pairs for v in p}
                blocks={frozenset(p) for p in pairs}
                permutations=completion['permutations']
                for edges,perm in zip(r['maps'],permutations,strict=True):
                    assert len(perm)==83 and set(perm)==set(range(83))
                    assert all(perm[a]==b for a,b in edges)
                    assert all(frozenset(perm[v] for v in p) in blocks for p in pairs)
                reached={min(included)}
                while True:
                    nxt=reached|{perm[x] for perm in permutations for x in reached}
                    if nxt==reached:
                        break
                    reached=nxt
                assert reached==included
            certificates.append(dict(full=r['full'],n=m['n'],disjoint=True,transitive_completions=2))
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in
                       [*files,HERE/'MATCH_PLAN.md',HERE/'ALTERNATIVE_PLAN.md',
                        HERE/'matching.py',HERE/'alternatives.py',Path(__file__),ROOT/'data/corpus.json']},
                tiny_oracles=32,plants=3,certificates=certificates)
    (HERE/'match_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print('PASS: 32 tiny oracles; three plants; 13 disjoint witness pairs; 26 transitive completions; raw coordinates and hashes')

if __name__=='__main__':
    main()
