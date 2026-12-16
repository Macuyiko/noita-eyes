"""Remove deductions unrelated to the already-proved first rank equation.

This is a post-proof readability reduction, not a new fit or inference search.
The independent verifier must accept the reduced proof unchanged in meaning.
"""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('certificate_verifier',HERE/'audit.py'); A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

def main():
    result=json.loads((HERE/'result.json').read_bytes()); proof=result['proof']
    assert proof['status']=='UNSAT' and proof['kind']=='integer' and proof['integer_combination']==0
    assert all(s['kind']=='xor_alias' and max(s['terms'])<proof['original_xors'] for s in proof['steps'])
    variables={v for v,c in result['integers'][0]['coefficients']}; selected=[]
    for step in proof['steps']:
        if max(step['variables']) in variables: selected.append(dict(step,row=proof['original_xors']+len(selected)))
    reduced=dict(proof,steps=selected)
    final=A.verify(result['model'],result['integers'],reduced)
    used=sorted({j for s in selected for j in s['terms']})
    out=dict(proof=reduced,source_xor_rows=used,final_contradiction=final,
             original_aliases=len(proof['steps']),retained_aliases=len(selected),posthoc_readability_reduction=True,
             source_receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
             reduction_code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'reduced_certificate.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(aliases=len(selected),source_xor_rows=len(used),final=final)))

if __name__=='__main__': main()
