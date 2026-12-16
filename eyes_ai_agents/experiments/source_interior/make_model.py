"""Create a separate, precisely reviewed optional-first-identity formulation."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'interior_recency'
old=(PRIOR/'model.py').read_text(encoding='utf-8')
index=json.loads((PRIOR/'results/index.json').read_text())
assert hashlib.sha256((PRIOR/'model.py').read_bytes()).hexdigest()==index['code_hashes']['model.py']
changes=[
 ('m.Add(sum(active)<=cap);m.AddElement(k,active,0)','m.Add(sum(active)<=cap)'),
 ('                if t==0:m.Add(center[c]==0)\n                else:m.Add(s==sides[offset]).OnlyEnforceIf(center[c])',
  '                if t>0:m.Add(s==sides[offset]).OnlyEnforceIf(center[c])'),
 ("            r=m.NewIntVar(1,n-1,f'rank_{ri}_{t}')\n            m.Add(r==1+sum(terms))",
  "            r=m.NewIntVar(0,n-1,f'rank_{ri}_{t}')\n            if t==0:\n                m.Add(r==0).OnlyEnforceIf(center[c])\n                m.Add(r==1+sum(terms)).OnlyEnforceIf(center[c].Not())\n            else:\n                m.Add(r==1+sum(terms))")]
new=old
for a,b in changes:
    assert new.count(a)==1
    new=new.replace(a,b)
new=new.replace('Compact exact CP model. No downloaded implementation is executed/imported.',
                'Source-policy optional initial identity; separate derivative of N79.')
with (HERE/'model.py').open('x',encoding='utf-8',newline='\n') as f:f.write(new)
report={'prior_model_sha256':hashlib.sha256((PRIOR/'model.py').read_bytes()).hexdigest(),
        'new_model_sha256':hashlib.sha256((HERE/'model.py').read_bytes()).hexdigest(),
        'semantic_changes':changes,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
with (HERE/'model_derivation.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print('Created separate source-policy model with3explicit semantic edits; N79unchanged.')
