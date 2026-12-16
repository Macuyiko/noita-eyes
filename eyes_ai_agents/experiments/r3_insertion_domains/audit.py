from inputs import HERE,ROOT,load_corpus
from pathlib import Path
from exact import SPANS
import json,hashlib
def read(name):
    return [tuple(map(int,l.split())) for l in (HERE/name).read_text().splitlines()]
rows=[r[1:] for r in load_corpus().values()]
assert read('eyes.in')==[(len(r),*r) for r in rows]
jobs={j[:3]:j[3:] for j in read('eyes.jobs')}
assert len(jobs)==173
for stem in ('eyes','rev'):
    for mode in range(4):
        x=read(f'{stem}{mode}.out')
        assert {r[:3] for r in x}==set(jobs) and len(x)==len(jobs)
        assert all(r[3] for r in x)
for r in json.loads((HERE/'plants.json').read_text()):
    i,s,k,*G=read(r['tag']+'.jobs')[0]
    ct=[]
    for word in r['heads']:
        deck=r['key'][:];out=[]
        for h in word:
            assert h<k
            out.append(deck[h])
            deck=[deck[p] for p in (G if h==0 else [(x+s)%83 for x in range(83)])]
        ct.append(tuple([len(out),*out]))
    assert ct==read(r['tag']+'.in')
    for a,x,b,y,n in SPANS:
        assert r['heads'][a][x:x+n]==r['heads'][b][y:y+n]
assert len(read('plants.out'))==12 and all(r[-1] for r in read('plants.out'))
exact=[json.loads(p.read_text()) for p in HERE.glob('exact_*.json')]
assert len(exact)==8 and all(r['status']=='schedule_cap' and r['cuts']=={'base_deck_conflict':2500} for r in exact)
v=json.loads((HERE/'localized.json').read_text())
assert [r['raw'] for r in v['scores'] if r['score']==0]==[67]
assert min(v['single_map'])==12
fs=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.out','.json','.in','.jobs') and p.name not in ('result.json','registration.json')]
fs.extend([ROOT/'data/corpus.json',ROOT/'experiments/r3_shared_prefix/scan.cpp',ROOT/'experiments/r3_schedule_learning/learn.py'])
(HERE/'result.json').write_text(json.dumps(dict(compatible_local_settings=173,exact=exact,single_map_minimum=12,one_reject=[r['raw'] for r in v['scores'] if r['score']<=1],
    coordinates='zero-based header-inclusive half-open',
    sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in fs}),indent=2))
