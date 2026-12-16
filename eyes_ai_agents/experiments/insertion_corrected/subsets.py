import hashlib
import json
from pathlib import Path

from run import ROOT,HERE,R,NAMES,WINDOWS,aligns,certificate

full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
for mask in range(1,7):
    selected=[i for i in range(3) if mask>>i&1]
    results=[]
    for framing,offset in [('ordinary',0),('external',1),('initial_center',2)]:
        rows=[full[p][offset:] for p in NAMES]
        ties=[aligns(offset)[i] for i in selected]
        for H in ([66] if offset==2 else range(83)):
            p=R.compile_relations(rows,83,H,ties,allow_center=True)
            results.append(dict(framing=framing,payload_raw_offset=offset,H=H,
                                problem=p,certificate=certificate(p)))
    files=[ROOT/'data/corpus.json',HERE/'SUBSETS_PLAN.md',HERE/'run.py',
           ROOT/'experiments/bank_relations/relations.py',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; named payload offset',
             allow_center=True,full_corpus_symbols=1036,windows=[WINDOWS[i] for i in selected],results=results)
    (HERE/f'subset_{mask}.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(mask,{framing:sum(c['certificate']['status']=='PARITY_CONTRADICTION'
                          for c in results if c['framing']==framing)
                for framing in ('ordinary','external','initial_center')})
