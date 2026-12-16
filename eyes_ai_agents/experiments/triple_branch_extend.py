"""Extend the 120 minimum-edit explanations without adding edits."""
from triple_branch_edits import compatibility,here,src,rows
from pathlib import Path
import json,hashlib
gapfile=here/'triple_branch_gap.json'
winner,=[r for r in json.loads(gapfile.read_bytes())['results'] if r['minimum'] is not None]
gap=winner['w4_omitted']
def feasible(a,b,sol):
    west=rows['W4'][a+2:gap]+rows['W4'][gap+1:b+3]
    tr=[rows['E4'][a:b],west,rows['E5'][a+1:b+1]]
    assert all(len(t)==b-a for t in tr)
    return compatibility(tr,{(57+j-a,i) for j,i in sol},(gap-a-2,1))
res=[]
for sol in winner['solutions']:
    a,b=57,102
    while a and feasible(a-1,102,sol):a-=1
    while b<min(len(rows['E4']),len(rows['W4'])-3,len(rows['E5'])-1) and feasible(57,b+1,sol):b+=1
    res.append(dict(sol=sol,left=a,right=b,joint=feasible(a,b,sol)))
from collections import Counter
print(Counter((r['left'],r['right'],r['joint']) for r in res))
(here/'triple_branch_extend.json').write_text(json.dumps(dict(results=res,coords='raw0 E4 half-open, extensions already exposed; frozen gap and edit times, charts can complete on extension',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,gapfile,Path(__file__),here/'triple_branch_edits.py')})))
