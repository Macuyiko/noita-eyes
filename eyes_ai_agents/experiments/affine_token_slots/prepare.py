"""Make an exact two-expression derivative, keep old kernel untouched."""
import hashlib
from pathlib import Path

HERE=Path(__file__).resolve().parent;old=HERE.parent/'joint_token_order/model.py';source=old.read_text()
assert hashlib.sha256(old.read_bytes()).hexdigest()=='e86ae142ebbe348112d2148b820bc566f4f1b4a445ea7d3a7438d8ef54e2bfa2'
changes=[('                    m.Add(slot==p[b]-sum(before(u,b) for u in members)).OnlyEnforceIf(left[b])\n                    m.Add(slot==p[b]+sum(before(b,u) for u in members)).OnlyEnforceIf(left[b].Not())',
          '                    m.Add(slot==p[b]+len(members)*(1-left[b])-sum(before(u,b) for u in members))'),
         ('                    m.Add(slot==k-1-count).OnlyEnforceIf(left[b]);m.Add(slot==k+1+len(members)-count).OnlyEnforceIf(left[b].Not())',
          '                    m.Add(slot==k+1+len(members)-count-(len(members)+2)*left[b])')]
for before,after in changes:assert source.count(before)==1;source=source.replace(before,after)
with (HERE/'model.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Created two-expression affine derivative; original kernel unchanged.')
