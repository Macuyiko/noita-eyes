"""Slide one inserted W4 symbol; it gives W4 a fresh chart at the gap."""
from triple_branch_edits import here,src,rows,search
from pathlib import Path
import json,hashlib
lo,hi=-11,34
left=rows['E4'][68+lo:68+hi]
right=rows['E5'][69+lo:69+hi]
wstart=71+lo-1
west=rows['W4'][wstart:71+hi]
assert len(west)==len(left)+1
res=[]
for gap in range(len(west)):
    aligned=west[:gap]+west[gap+1:]
    rec=search([left,aligned,right],cap=2,insert=(gap,1))
    res.append(dict(w4_omitted=wstart+gap,**rec))
print([(r['w4_omitted'],r['minimum'],len(r.get('solutions',[]))) for r in res if r['minimum'] is not None],flush=True)
(here/'triple_branch_gap.json').write_text(json.dumps(dict(results=res,coords='raw0 E4[57:102), E5[58:103), W4[59:105) with one omitted; substitution times relative to E4 57; indices E4 W4 E5',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),here/'triple_branch_edits.py')})))
