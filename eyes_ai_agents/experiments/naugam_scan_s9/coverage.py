import json
from collections import Counter
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    path=ROOT/'experiments/naugam_fixed_origin_s7/coverage.json';prior=json.loads(path.read_bytes())
    for p,value in prior['hashes'].items():assert sha(ROOT/p)==value,p
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());manifest=json.loads((HERE/'manifest.json').read_bytes())
    assert audit['status']=='PASS'and manifest['remaining_order']==prior['remaining_order']
    rows=prior['included_cases'];target=next(r for r in rows if r['parameter']==dict(d=32,s=9))
    assert target['actual_status']==target['control_status']=='UNRUN'
    assert len(result['outcomes'])==2
    for record in result['outcomes']:target[record['kind']+'_status']=record['native']['status']
    target.update(experiment='N886',proof_checked=False,encoding='original_fixed_slot_no_later_channels')
    target['control_existence_check_pass']=target['control_status']=='SATISFIABLE'
    report=dict(model=prior['model'],actual_status_counts=dict(Counter(r['actual_status']for r in rows)),
        control_status_counts=dict(Counter(r['control_status']for r in rows)),included_cases=rows,
        remaining_order=[r['parameter']for r in rows if r['actual_status']=='UNRUN'],
        unresolved_actual_attempts=[r['parameter']for r in rows if r['actual_status']=='UNKNOWN'],
        body_frame=prior['body_frame'],caveat=prior['caveat'],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[path,HERE/'result.json',HERE/'audit.json',HERE/'manifest.json',HERE/'coverage.py']})
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n');print(report['actual_status_counts'])
if __name__=='__main__':main()
