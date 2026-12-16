import hashlib
import itertools
import json
from pathlib import Path

from run import ROOT,HERE,R,NAMES,WINDOWS,aligns,check_truth,certificate

checks=0
for initial in itertools.permutations(range(4)):
    for k in range(4):
        for row in itertools.product(range(4),repeat=4):
            deck=list(initial);slots=[]
            for c in row:
                r=deck.index(c);slots.append(r);deck.pop(r);deck.insert(k,c)
            ties=[(0,i,0,j,1) for i,j in itertools.combinations(range(4),2) if slots[i]==slots[j]]
            problem=R.compile_relations([row],4,initial[k],ties,allow_center=True)
            check_truth(problem,list(initial),k)
            checks+=1
assert checks==24576
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
results=[]
for framing,offset in [('ordinary',0),('external',1),('initial_center',2)]:
    rows=[full[p][offset:] for p in NAMES]
    for H in ([66] if offset==2 else range(83)):
        p=R.compile_relations(rows,83,H,aligns(offset),allow_center=True)
        results.append(dict(framing=framing,payload_raw_offset=offset,H=H,
                            problem=p,certificate=certificate(p)))
files=[ROOT/'data/corpus.json',HERE/'IDENTITY_PLAN.md',HERE/'run.py',
       ROOT/'experiments/bank_relations/relations.py',Path(__file__)]
out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
         coordinates='zero-based header-inclusive half-open; named payload offset',
         allow_center=True,full_corpus_symbols=1036,tiny_physical_cases=checks,
         windows=WINDOWS,results=results)
(HERE/'identity.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
for framing in ('ordinary','external','initial_center'):
    cases=[x['certificate']['status'] for x in results if x['framing']==framing]
    print(framing,{s:cases.count(s) for s in sorted(set(cases))})
