from inputs import HERE,ROOT,load_corpus,merged
from pathlib import Path
import json,hashlib
def rows(name):
    return [tuple(map(int,s.split())) for s in (HERE/name).read_text().splitlines()]
def outcomes(name):
    r=rows(name)
    out={v[:4]:v[4] for v in r}
    assert len(r)==len(out)
    return out
corpus=list(load_corpus().values())
assert rows('eyes.in')==[(len(v),*v) for v in corpus]
expected=set()
for (d,s),(k,masks) in merged(37).items():
    if k!=37:continue
    for p in range(37):
        if masks[0]&(1<<p) and (p-d)%83<37:
            expected.add((d,s,p,33))
            if (p-2*d)%83<37:expected.add((d,s,p,27))
assert set(rows('eyes.jobs'))==expected
full=outcomes('eyes.out')
assert full==outcomes('eyes.ref') and full.keys()==expected
root=outcomes('roots.out')
assert root.keys()==expected and all(root[j]>=v for j,v in full.items())
assert all(full[83-d,-s%83,36-p,c]==v for (d,s,p,c),v in full.items())
for pre in [27,33]:
    tag=f'plant{pre}';j=rows(tag+'.jobs')[0]
    assert outcomes(tag+'.out')==outcomes(tag+'.ref')=={j:1}
    plant=json.loads((HERE/(tag+'.json')).read_text());key=plant['key']
    out=[]
    for w in plant['words']:
        deck=key[:];r=[]
        for h in w:
            r.append(deck[h]);k=(h+7)%83
            deck[h],deck[k]=deck[k],deck[h]
            deck=deck[49:]+deck[:49]
        out.append(r)
    assert rows(tag+'.in')==[(len(r),*r) for r in out]
    assert plant['words'][6][1:22]==plant['words'][8][1:22]
    assert out[6][21]==77 and out[8][21]==33
stats={str(c):dict(branches=sum(j[3]==c for j in full),root_only=sum(v for j,v in root.items() if j[3]==c),with_equalities=sum(v for j,v in full.items() if j[3]==c)) for c in [27,33]}
inputs=[p for p in HERE.iterdir() if p.name not in ('result.json','registration.json','RESULTS.md') and p.is_file() and p.suffix!='.bin']
inputs += [ROOT/'data/corpus.json',*(HERE.parent/'naugam_passage_slots'/f for f in ['eyes.masks','cap37.masks','sweep.cpp','reference.cpp'])]
result=dict(stats=stats,surviving_offsets=len({j[:2] for j,v in full.items() if v}),coordinates='zero-based header-inclusive half-open',sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs})
(HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(stats,result['surviving_offsets'])

