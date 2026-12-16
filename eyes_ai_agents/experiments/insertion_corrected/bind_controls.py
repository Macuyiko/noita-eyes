"""Post-run exact input/key bindings for the already recorded seeded plants."""
import hashlib
import json
import random
from pathlib import Path

from run import ROOT,HERE,R,NAMES,aligns,physical,check_truth

def digest_object(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

receipt=json.loads((HERE/'result.json').read_bytes())
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
bindings=[]
for control in receipt['controls']:
    offset={'ordinary':0,'external':1,'initial_center':2}[control['framing']]
    rng=random.Random(control['seed'])
    deck=rng.sample(range(83),83);k=rng.randrange(1,82)
    if offset==2:
        j=deck.index(66);deck[k],deck[j]=deck[j],deck[k]
    positions=[(p,i) for p,name in enumerate(NAMES) for i in range(len(full[name])-offset)]
    parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in aligns(offset):
        for i in range(n):
            parent[root((a,s+i))]=root((b,t+i))
    available=[r for r in range(83) if r!=k]
    codes={root(x):rng.choice(available) for x in positions}
    rows=[];inputs=[]
    for p,name in enumerate(NAMES):
        d=deck[:];row=[];ops=[]
        for i in range(len(full[name])-offset):
            r=codes[root((p,i))];c=d.pop(r);d.insert(k,c)
            row.append(c);ops.append(r)
        rows.append(row);inputs.append(ops)
    assert physical(deck,k,rows)==inputs
    problem=R.compile_relations(rows,83,deck[k],aligns(offset))
    check_truth(problem,deck,k)
    assert control['center']==deck[k] and control['equations']==len(problem['equations'])
    assert control['components']==len(problem['components'])
    bindings.append(dict(seed=control['seed'],framing=control['framing'],
                         source_sha256=digest_object(rows),input_slots_sha256=digest_object(inputs),
                         key_sha256=digest_object(dict(deck=deck,depth=k))))
out=dict(scope='Post-run source/key binding only; original control/target outcomes unchanged',
         serialization='SHA256 of UTF8 compact sorted-key JSON',bindings=bindings,
         script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         original_receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest())
(HERE/'control_bindings.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:24 original control inputs, rank streams and keys regenerated and hash-bound')
