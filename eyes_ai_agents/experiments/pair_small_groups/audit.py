"""Independent raw-map, fixed-pair and projective-matrix checks."""
import gzip
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
receipt=json.loads((HERE/'result.json').read_bytes())
for name,value in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
maps=[]
for a,s,b,t,n in receipt['windows']:
    edges=[(full[a][s+i],full[b][t+i]) for i in range(1,n)];m=dict(edges)
    assert all(m[x]==y for x,y in edges) and len(set(m.values()))==len(m);maps.append(m)
assert maps==[{int(x):y for x,y in m.items()} for m in receipt['maps']]
graph={x:set() for x in range(83)}
for m in maps:
    for x,y in m.items():
        graph[x].add(y);graph[y].add(x)
core={13}
while True:
    more=core|set().union(*(graph[x] for x in core))
    if more==core:
        break
    core=more
fixed=sorted(x for x in core if maps[3].get(x)==x)
assert sorted(core)==receipt['core'] and len(core)==68
assert fixed==receipt['fixed'] and len(fixed)==8
assert maps[3][51]==26 and maps[3][26]==20


def cycles(p):
    unused=set(range(13));result=[]
    while unused:
        start=min(unused);orbit=[start];nxt=p[start]
        while nxt!=start:
            orbit.append(nxt);nxt=p[nxt]
        unused-=set(orbit);result.append(len(orbit))
    return tuple(sorted(result))


def summarize(perms):
    inventory=Counter();maximum=-1
    for p in perms:
        t=cycles(p);inventory[t]+=1
        fixed=t.count(1);pairs=fixed*(fixed-1)//2+t.count(2)
        if max(t)>=3:
            maximum=max(maximum,pairs)
    return maximum,[dict(type=list(t),count=n) for t,n in sorted(inventory.items())]


saved=json.loads(gzip.decompress((HERE/'groups.json.gz').read_bytes()))
affine={tuple((a*(i+1)+b-1)%13 for i in range(13)) for a in range(1,13) for b in range(13)}
assert len(affine)==156 and summarize(affine)[0]==0
for group,report in zip(saved,receipt['small_groups']):
    permutations={tuple(x) for x in group['permutations']}
    assert len(permutations)==report['actual_order']==report['expected_order']
    assert hashlib.sha256(json.dumps(sorted(permutations),sort_keys=True,separators=(',',':')).encode()).hexdigest()==report['group_sha256']
    reachable={tuple(range(13))};stack=list(reachable)
    while stack:
        p=stack.pop()
        for g in report['generators']:
            q=tuple(p[g[i]] for i in range(13))
            assert q in permutations
            if q not in reachable:
                reachable.add(q);stack.append(q)
    assert reachable==permutations
    maximum,inventory=summarize(permutations)
    assert maximum==report['max_noninvolutive_fixed_pairs']<8
    assert inventory==report['cycle_inventory']
    if group['id']!='13T7':
        assert permutations<=affine

# Independent PSL3(3): all determinant-one matrices acting on projective points.
points=[(1,a,b) for a in range(3) for b in range(3)]+[(0,1,a) for a in range(3)]+[(0,0,1)]
lookup={v:i for i,v in enumerate(points)};projective=set();matrices=0
for entries in itertools.product(range(3),repeat=9):
    a,b,c,d,e,f,g,h,i=entries
    determinant=(a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g))%3
    if determinant!=1:
        continue
    matrices+=1;perm=[]
    for x,y,z in points:
        v=((a*x+b*y+c*z)%3,(d*x+e*y+f*z)%3,(g*x+h*y+i*z)%3)
        first=next(t for t in v if t)
        normalized=tuple(t*(1 if first==1 else 2)%3 for t in v)
        perm.append(lookup[normalized])
    assert sorted(perm)==list(range(13));projective.add(tuple(perm))
assert matrices==len(projective)==5616
maximum,inventory=summarize(projective)
assert maximum==6 and inventory==receipt['small_groups'][6]['cycle_inventory']

assert len(receipt['intransitive_bounds'])==100
for bound in receipt['intransitive_bounds']:
    parts=bound['vertex_orbit_sizes'];assert sum(parts)==13 and len(parts)>1
    values=[a*(a-1)//2 for a in parts]+[a*b for a,b in itertools.combinations(parts,2)]
    assert bound['pair_orbit_bound']==max(values)<=66
boundary=receipt['boundary']['permutation']
assert summarize([boundary])[0]==45 and sum(t-1 for t in cycles(boundary))%2==0
assert [tuple(sorted((boundary[a],boundary[b]))) for a,b in [(0,3),(1,3)]]==[(1,3),(2,3)]
source=(HERE/'catalog.grp').read_text();page=(HERE/'catalog_page.html').read_text()
assert 'PSL(3,3)' in source and all(f'13T{i}' in page for i in range(1,10))
assert [x['id'] for x in receipt['catalog']]==[f'13T{i}' for i in range(1,10)]
chart=json.loads((HERE/'chart.json').read_bytes())
for name,value in chart['hashes'].items():
    assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==value
eligible={x for x in graph if graph[x]<={x}}
assert sorted(eligible)==chart['eligible'] and len(eligible)==13
assert not any({(start+k*step)%83 for k in range(5)}<=eligible
               for start in range(83) for step in range(1,83))
assert chart['retained']==[] and chart['charts_tested']==6806
control=chart['positive_control']
assert {44,56,68,80,9}==set(control['eligible'])
assert any(x['a']==7 and x['b']==19 for x in control['retained'])
for candidate in control['retained']:
    inverse=pow(candidate['a'],-1,83)
    preimage={(inverse*(v-candidate['b']))%83 for v in range(78,83)}
    assert preimage==set(control['eligible'])==set(candidate['auxiliary'])
prototype=json.loads((HERE/'pivot.json').read_bytes())
assert prototype['code_sha256']==hashlib.sha256((HERE/'pivot.py').read_bytes()).hexdigest()
import random
prototype_steps=0
for binding in prototype['bindings']:
    rng=random.Random(binding['seed']);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in range(2)]
    codes=[rng.randrange(71) for _ in range(500)];traces=[]
    heads=[(i,j) for i in range(1,13) for j in range(i+1,13)]
    for initial in starts:
        # Identity-to-position maps, opposite to the prototype's state array.
        where={c:i for i,c in enumerate(initial)};row=[]
        for code in codes:
            if code>=66:
                row.append(labels[78+code-66])
            else:
                i,j=heads[code]
                c0=next(c for c,p in where.items() if p==0)
                ci=next(c for c,p in where.items() if p==i)
                cj=next(c for c,p in where.items() if p==j)
                a,b=sorted((ci,cj));rank=a*(25-a)//2+b-a-1
                row.append(labels[rank]);where[ci]=0;where[cj]=i;where[c0]=j
            prototype_steps+=1
        traces.append(row)
    def digest(value):
        return hashlib.sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()
    assert digest(dict(labels=labels,starts=starts))==binding['key_sha256']
    assert digest(codes)==binding['input_sha256'] and digest(traces)==binding['output_sha256']
    forward={};backward={}
    for a,b in zip(*traces):
        assert forward.setdefault(a,b)==b and backward.setdefault(b,a)==a
assert prototype_steps==prototype['checked_steps']==16000
out=dict(status='PASS',small_group_elements=sum(g['actual_order'] for g in receipt['small_groups']),
         independent_SL3_matrices=matrices,nontrivial_vertex_partitions=100,
         static_auxiliary_candidates=sorted(eligible),packed_affine_charts_retained=0,
         independent_prototype_steps=prototype_steps,
         classification_completeness='External primary catalog premise, not independently re-proved',
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                 (HERE/'result.json',HERE/'groups.json.gz',HERE/'chart.json',HERE/'pivot.json',Path(__file__))})
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:5980 catalog-group elements,5616 independent projective matrices,raw stutter/orbit certificate')
