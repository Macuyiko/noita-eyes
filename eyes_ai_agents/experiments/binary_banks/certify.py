"""Post-fit extract GF(2) row-combination certificates; no model refit."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
source=ROOT/'experiments/bank_relations/results/report.json';report=json.loads(source.read_text());certificates=[]
for case in report['actual']:
    problem=case['problem'];H=problem['H']
    if problem['structural']:
        certificates.append(dict(H=H,kind='STRUCTURAL',witness=problem['structural'][0]));continue
    basis={};certificate=None
    for i,e in enumerate(problem['equations']):
        row=sum((c%2)<<j for j,c in enumerate(e['coefficients']));rhs=e['rhs']%2;combination=1<<i
        for pivot,(a,b,w) in sorted(basis.items()):
            if row>>pivot&1:row^=a;rhs^=b;combination^=w
        if not row:
            if rhs:
                certificate=[j for j in range(len(problem['equations'])) if combination>>j&1];break
        else:
            pivot=(row&-row).bit_length()-1;basis[pivot]=(row,rhs,combination)
    certificates.append(dict(H=H,kind='ODD_ROW_SUM' if certificate else 'NO_MOD2_CERTIFICATE',equation_indices=certificate))
result=dict(scope='Post-fit certificate extraction only from unchanged frozen N88 necessary equations; not a new model or key search.',
    certificates=certificates,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
with (HERE/'results/parity_certificates.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print({kind:sum(c['kind']==kind for c in certificates) for kind in ['STRUCTURAL','ODD_ROW_SUM','NO_MOD2_CERTIFICATE']})
