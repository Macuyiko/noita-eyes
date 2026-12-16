import hashlib
import json
from pathlib import Path

from run import ROOT,HERE,R,NAMES,WINDOWS,aligns,certificate

full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
results=[]
for framing,offset in [('ordinary',0),('external',1),('initial_center',2)]:
    rows=[full[p][offset:] for p in NAMES]
    for H in ([66] if offset==2 else range(83)):
        p=R.compile_relations(rows,83,H,aligns(offset)[:3],allow_center=True)
        results.append(dict(framing=framing,payload_raw_offset=offset,H=H,
                            problem=p,certificate=certificate(p)))
files=[ROOT/'data/corpus.json',HERE/'ABLATION_PLAN.md',HERE/'run.py',
       ROOT/'experiments/bank_relations/relations.py',Path(__file__)]
out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
         coordinates='zero-based header-inclusive half-open; named payload offset',
         allow_center=True,full_corpus_symbols=1036,windows=WINDOWS[:3],results=results)
(HERE/'ablation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
for framing in ('ordinary','external','initial_center'):
    cases=[x['certificate']['status'] for x in results if x['framing']==framing]
    print(framing,{s:cases.count(s) for s in sorted(set(cases))})
