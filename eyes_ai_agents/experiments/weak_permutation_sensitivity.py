"""Sensitivity of the fixed-generator certificate under anchor deletions and H3 reassignments."""
import json
from itertools import combinations, permutations
from collections import Counter
from hashlib import sha256
from pathlib import Path
from weak_permutation_orbits import CORPUS, ties, components, pack, WINDOWS

def witness(edges):
    blocks=components(edges)
    if any(not lengths for _,lengths in blocks):return None
    # Try a single 83-cycle first, then all divisors of lcm(1..83).
    import math
    rings=pack(blocks,83) or pack(blocks,math.lcm(*range(1,84)))
    if rings is None:return None
    free=iter(sorted(set(range(83))-{x for pos,_ in blocks for x in pos}))
    cycles=[[slots[t] if t in slots else next(free) for t in range(n)] for n,slots in rings]
    cycles.extend([v] for v in free)
    g={x:cy[(i+1)%len(cy)] for cy in cycles for i,x in enumerate(cy)}
    assert sorted(g.values())==list(range(83))
    for x,y,n in edges:
        for _ in range(n):x=g[x]
        assert x==y
    return cycles

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    weights=Counter((data[a][i],data[b][j],j-i) for group in e.values() for (a,i),(b,j) in group)
    edges=set(weights)
    calls=Path(__file__).with_name('weak_permutation_orbits.json')
    extra={(r['source'][2],r['target'][2],r['target'][1]-r['source'][1]) for r in json.loads(calls.read_bytes())['calls']}
    assert len(extra)==4
    critical=[x for x in sorted(edges) if not any(l==[19] for _,l in components(edges-{x}))]
    repairs=[]
    for count in range(3):
        for cut in combinations(sorted(edges),count):
            cycles=witness((edges-set(cut))|extra)
            if cycles:
                repairs.append(dict(cut=cut,weight=sum(weights[x] for x in cut),cycles=cycles))
        if repairs:break
    print(critical,[(r['cut'],r['weight']) for r in repairs])
    pairs=sorted((x,y) for (x,y,n),w in weights.items() if n==3 and w==2)
    assert len(pairs)==5
    results=[]
    for perm in permutations([y for x,y in pairs]):
        raw={k:v.copy() for k,v in data.items()}
        remap=dict(zip([y for x,y in pairs],perm))
        for _,(k,t) in e['H3']:
            raw[k][t]=remap.get(data[k][t],data[k][t])
        assert ties(raw)==e
        anchors={(raw[a][i],raw[b][j],j-i) for group in e.values() for (a,i),(b,j) in group}
        blocks=components(anchors)
        forced=[n[0] for _,n in blocks if len(n)==1]
        possible=witness(anchors)
        if possible:
            for a,i,b,j,n in WINDOWS.values():
                assert len(raw[a][i:i+n])==n and len(raw[b][j:j+n])==n
        results.append(dict(permutation=perm,real=raw==data,forced=forced,cycles=possible))
    print(Counter((bool(r['cycles']),tuple(sorted(r['forced']))) for r in results))
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(critical=critical,extra=sorted(extra),repairs=repairs,controls=results,coordinates='raw zero-based header-inclusive; tuples are source, destination, forward steps',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,calls,p.with_name('weak_permutation_orbits.py'),p.with_name('paperclip_hidden_predecessor.py'))}),indent=1))

if __name__=='__main__':main()
