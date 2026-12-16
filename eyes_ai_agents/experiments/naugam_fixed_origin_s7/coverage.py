import hashlib,json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    prior=ROOT/'experiments/naugam_scan_block03/coverage.json';old=json.loads(prior.read_bytes())
    for path,value in old['hashes'].items():assert sha(ROOT/path)==value,path
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    manifest=json.loads((HERE/'manifest.json').read_bytes());assert manifest['previous_coverage_sha256']==sha(prior)
    rows=old['included_cases'];target=next(r for r in rows if r['parameter']==dict(d=34,s=7))
    assert target['actual_status']==target['control_status']=='UNRUN'
    if result['outcomes']:
        assert audit['small_strict_gate_pass']and len(result['outcomes'])==2
        for rec in result['outcomes']:
            target[rec['kind']+'_status']=rec['native']['status']
            if rec['kind']=='control':target['control_existence_check_pass']=rec['native']['existence_check_pass']
        target.update(experiment='N880',proof_checked=False,encoding='original_fixed_slot_plus_root_and_origin_channels')
    report=dict(model=old['model'],actual_status_counts=dict(Counter(r['actual_status']for r in rows)),
        control_status_counts=dict(Counter(r['control_status']for r in rows)),included_cases=rows,
        remaining_order=[r['parameter']for r in rows if r['actual_status']=='UNRUN'],
        unresolved_actual_attempts=[r['parameter']for r in rows if r['actual_status']=='UNKNOWN'],
        body_frame=old['body_frame'],caveat=old['caveat'],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[prior,HERE/'result.json',HERE/'manifest.json',HERE/'audit.json',HERE/'coverage.py']})
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n');print(report['actual_status_counts'])


if __name__=='__main__':main()
