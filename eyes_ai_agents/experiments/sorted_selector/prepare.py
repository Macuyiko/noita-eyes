"""Exact selector membership representation change, immutable parent source."""
import hashlib
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
old=ROOT/'experiments/affine_token_slots/model.py';source=old.read_text()
# Pin the inherited scalar equations by their N94 result bindings.
import json
binding=json.loads((ROOT/'experiments/affine_token_slots/results/bindings.json').read_text())
assert hashlib.sha256(old.read_bytes()).hexdigest()==binding['code']['model.py']
before="""    active=[m.NewBoolVar(f'active_{j}') for j in range(n)];m.Add(sum(active)<=cap);m.AddElement(k,active,0)
    zero=m.NewBoolVar('insertion_zero');m.Add(k==0).OnlyEnforceIf(zero);m.Add(k!=0).OnlyEnforceIf(zero.Not())
    m.Add(active[n-1]==1);m.Add(active[0]+zero==1)"""
after="""    assert 1<=cap<=n-1
    active=[m.NewIntVar(0,n-1,f'alphabet_{j}') for j in range(cap)]
    for j,v in enumerate(active):
        m.Add(v!=k)
        if j:m.Add(active[j-1]<v)
    zero=m.NewBoolVar('insertion_zero');m.Add(k==0).OnlyEnforceIf(zero);m.Add(k!=0).OnlyEnforceIf(zero.Not())
    m.Add(active[-1]==n-1);m.Add(active[0]==0).OnlyEnforceIf(zero.Not())"""
assert source.count(before)==1;source=source.replace(before,after)
before='                m.AddElement(slot,active,1);cache[key]=slot'
after="                letter=m.NewIntVar(0,cap-1,f'letter_{len(cache)}');m.AddElement(letter,active,slot);cache[key]=slot"
assert source.count(before)==1;source=source.replace(before,after)
with (HERE/'model.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
worker=(ROOT/'experiments/joint_token_order/worker.py').read_text()
before="active=[j for j,v in enumerate(active) if solver.Value(v)]"
after="active=[solver.Value(v) for v in active]"
assert worker.count(before)==1;worker=worker.replace(before,after)
with (HERE/'worker.py').open('x',encoding='utf-8',newline='\n') as f:f.write(worker)
print('Prepared sorted-selector model and corresponding witness decoder;parents unchanged.')
