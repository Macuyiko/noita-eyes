import hashlib
import json
from audit import HERE, ROOT, digest
from prepare import getmaps, graph, group, wire
import ast

r=json.loads((HERE/'result.json').read_text())
cases=json.loads((HERE/'cases.json').read_text())
rows=(HERE/'families.txt').read_text().splitlines()
expected={}
i=0
while i<len(rows):
    idx,n,ng,w,ne=map(int,rows[i].split())
    orbit=list(map(int,rows[i+ng+1].split()))
    expected[idx,orbit[0]]=(w,n)
    i+=2+ng+ne
eligible={s['index'] for s in r['survivors'] if s['order']>=3*s['size']}
assert {idx for idx,anchor in expected}==eligible
counts={}
for tag in ['all','cross']:
    seen={}
    for line in (HERE/(tag+'.out')).read_text().splitlines():
        status,idx,anchor,w,n,reps,nc=line.split()
        assert status=='EXHAUSTED' and (tag!='cross' or int(reps)==int(n))
        key=int(idx),int(anchor)
        assert key not in seen
        seen[key]=(int(w),int(n))
        counts[tag]=counts.get(tag,0)+int(nc)
    assert seen==expected
plant=(HERE/'plant.txt').read_text().splitlines()
n,width,ne=map(int,plant[0].split())
moves=[list(map(int,x.split())) for x in plant[1:1+n]]
edges=[list(map(int,x.split())) for x in plant[1+n:]]
def replay(key,chart):
    assert len(set(chart.values()))==len(chart)
    assert all(moves[key[k]][chart[a]]==chart[b] for a,k,b in edges)
planted=json.loads((HERE/'plant_key.json').read_text())
replay(planted['key'],{planted['labels'][i]:i for i in planted['kept']})
raw=(HERE/'plant.out').read_text().splitlines()
replay(list(map(int,raw[0].split()[2:])),dict(tuple(map(int,line.split())) for line in raw[1:]))
fast=(HERE/'fastplant.out').read_text().splitlines()
replay(list(map(int,fast[0].split()[3:])),dict(tuple(map(int,s.split('='))) for s in fast[1].split()))
for t in cases['targets']:
    assert (HERE/(t+'.out')).read_text().split()==['EXHAUSTED',str(216**3)]
out=dict(group_orbits=len(expected),groups=len(eligible),last_move_checks=counts,
         raw_triples=sum(n**3 for w,n in expected.values()),plant_edges=len(edges),plant_nodes=len(planted['kept']),
         coordinate_convention=r['coordinates'],corpus_sha256=r['hashes']['data/corpus.json'],
         hashes={p.name:digest(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.suffix in ('.g','.cpp','.out','.txt','.py','.json') and p.name not in ('final.json','registration.json')})
(HERE/'final.json').write_text(json.dumps(out,indent=2))
print({k:v for k,v in out.items() if k!='hashes'})
