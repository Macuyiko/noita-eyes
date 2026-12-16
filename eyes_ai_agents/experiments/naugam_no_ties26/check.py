from pathlib import Path
import hashlib, json, sys
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path[:0]=[str(here.parent/'naugam_passage_slots'),str(root)]
from all26 import exact
from eyes import load_corpus
def rows(name):
    return [tuple(map(int,line.split())) for line in (here/name).read_text().splitlines()]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
corpus=list(load_corpus().values())
assert rows('eyes.in')==[(len(r),*r) for r in corpus]
masks={pair:v[0] for pair,(_,v) in exact().items()}
jobs={(d,s,p) for (d,s),m in masks.items() if d<=41 and s for p in range(83) if m>>p&1}
assert len(jobs)==2302 and jobs==set(rows('jobs.in'))
for (d,s),m in masks.items():
    assert sum(1<<((25-p)%83) for p in range(83) if m>>p&1)==masks[83-d,-s%83]
rotation={}
for s in range(1,83):
    for c in range(83):
        times={t for row in corpus for t,x in enumerate(row) if x==c}
        if not any(all((p+t*s)%83<26 for t in times) for p in range(83)):
            rotation[s]=c
            break
assert len(rotation)==82
assert len(set().union(*map(set,corpus)))==83
stages={}
for name in ['first','second','third','fourth','replay','shave','deep']:
    values=rows(name+'.out')
    assert len(values)==len(jobs) and {v[:3] for v in values}==jobs
    assert all(v[3] in (0,-1) for v in values)
    jobs={v[:3] for v in values if v[3]==-1}
    stages[name]=dict(excluded=len(values)-len(jobs),remaining=len(jobs))
assert not jobs
assert {r[:4] for r in rows('explicit.out')}=={r[:4] for r in rows('deep.out')}
plant=json.loads((here/'plant.json').read_text())
for key in ['plant.19.8.19.key','plant.19.8.19.shavekey']:
    initial=list(rows(key)[0])
    assert initial==plant['key']
    for word,line in zip(plant['words'],rows('plant.in'),strict=True):
        deck=initial.copy()
        assert len(word)==line[0]==len(line)-1
        for h,c in zip(word,line[1:]):
            assert deck[h]==c
            j=(h+plant['d'])%83
            deck[h],deck[j]=deck[j],deck[h]
            s=plant['s']
            deck=deck[-s:]+deck[:-s]
files=[p for p in here.iterdir() if p.suffix in {'.cpp','.py','.in','.out','.job','.key','.shavekey','.explicit'} or p.name=='plant.json']
files += [root/'data/corpus.json',*(here.parent/'naugam_passage_slots').glob('*26.masks')]
report=dict(coordinates='zero-based header-inclusive half-open',cells=sum(map(len,corpus)),stages=stages,explicit_rechecks=len(rows('explicit.out')),exact_plant_key=True,rotation_blocking_labels=rotation,sha256={p.relative_to(root).as_posix():sha(p) for p in sorted(files)})
(here/'result.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['cells'],stages)
