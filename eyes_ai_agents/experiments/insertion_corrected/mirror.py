import hashlib
import json
import random
from pathlib import Path

from run import ROOT,HERE,R,NAMES,aligns,certificate
from separate import compile_system,hash_object


def expand(problem):
    labels=[x for x in range(83) if x!=66]
    index={x:i for i,x in enumerate(labels)}
    def expression(key):
        p,x=key
        return [index[x],82+p]
    equations=[]
    for group in problem['components']:
        for key in group[1:]:
            coeff=[0]*91
            for j in expression(group[0])+expression(key):
                coeff[j]^=1
            equations.append(dict(coefficients=coeff,rhs=0,kind='same_bank',keys=[group[0],key]))
    for e in problem['equations']:
        coeff=[0]*91
        for group,c in zip(problem['components'],e['coefficients']):
            if c%2:
                for j in expression(group[0]):
                    coeff[j]^=1
        equations.append(dict(coefficients=coeff,rhs=e['rhs']%2,kind='distance',cells=e['cells']))
    return dict(components=[[i] for i in range(91)],equations=equations,
                structural=problem['structural'])


def plant(seed,lengths):
    rng=random.Random(seed)
    labels=rng.sample([x for x in range(83) if x!=66],82)
    left=set(labels[:41]);modes=[rng.randrange(2) for _ in range(9)];decks=[]
    for mode in modes:
        L=labels[:41] if mode==0 else labels[41:]
        R0=labels[41:] if mode==0 else labels[:41]
        decks.append(rng.sample(L,41)+[66]+rng.sample(R0,41))
    positions=[(p,i) for p,n in enumerate(lengths) for i in range(n)]
    parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in aligns(2):
        for i in range(n):
            parent[root((a,s+i))]=root((b,t+i))
    codes={root(x):rng.choice([r for r in range(83) if r!=41]) for x in positions}
    rows=[];slots=[]
    for p,n in enumerate(lengths):
        d=decks[p][:];row=[];ops=[]
        for i in range(n):
            r=codes[root((p,i))];c=d.pop(r);d.insert(41,c);row.append(c);ops.append(r)
        rows.append(row);slots.append(ops)
    problem=compile_system(rows,aligns(2));values=[]
    for group in problem['components']:
        colors={int(x in decks[p][:41]) for p,x in group}
        assert len(colors)==1;values.append(colors.pop())
    assert all(sum(a*b for a,b in zip(e['coefficients'],values))==e['rhs'] for e in problem['equations'])
    model=expand(problem);key=[int(x in left) for x in range(83) if x!=66]+modes
    assert all(sum(a*b for a,b in zip(e['coefficients'],key))%2==e['rhs'] for e in model['equations'])
    assert certificate(model)['status']=='NO_PARITY_CONTRADICTION'
    return dict(seed=seed,source_sha256=hash_object(rows),input_slots_sha256=hash_object(slots),
                key_sha256=hash_object(dict(decks=decks,depth=41)),status='PASS')


full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
rows=[full[p][2:] for p in NAMES]
controls=[plant(628100+i,list(map(len,rows))) for i in range(8)]
results=[]
for count in (3,4):
    problem=expand(compile_system(rows,aligns(2)[:count]))
    results.append(dict(window_count=count,problem=problem,certificate=certificate(problem)))
files=[ROOT/'data/corpus.json',HERE/'MIRROR_PLAN.md',HERE/'run.py',HERE/'separate.py',
       ROOT/'experiments/bank_relations/relations.py',Path(__file__)]
out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
         coordinates='zero-based header-inclusive half-open; payload raw offset2',
         full_corpus_symbols=1036,controls=controls,results=results)
(HERE/'mirror.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print([(x['window_count'],x['certificate']) for x in results])
