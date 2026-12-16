import hashlib,json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    previous=ROOT/'experiments/naugam_core_s13/coverage.json';old=json.loads(previous.read_bytes())
    for p,value in old['hashes'].items():assert sha(ROOT/p)==value,p
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());manifest=json.loads((HERE/'manifest.json').read_bytes())
    assert result['status']=='TERMINAL'and audit['status']=='PASS'and manifest['previous_coverage_sha256']==sha(previous)
    assert old['remaining_order'][:2]==manifest['batch']
    rows=old['included_cases']
    for s in audit['tested_s']:
        target=next(r for r in rows if r['parameter']['s']==s)
        assert target['actual_status']==target['control_status']=='UNRUN'
        for rec in result['outcomes']:
            if rec['parameter']['s']==s:target[rec['kind']+'_status']=rec['native']['status']
        target.update(experiment='N891',proof_checked=False,encoding='unchanged_N890_nested_core',control_seed=891000+s-14,
            control_matches_first54=True,control_existence_check_pass=target['control_status']=='SATISFIABLE')
    report=dict(model=old['model'],actual_status_counts=dict(Counter(r['actual_status']for r in rows)),
        control_status_counts=dict(Counter(r['control_status']for r in rows)),included_cases=rows,
        remaining_order=[r['parameter']for r in rows if r['actual_status']=='UNRUN'],
        unresolved_actual_attempts=[r['parameter']for r in rows if r['actual_status']=='UNKNOWN'],
        body_frame=old['body_frame'],caveat=old['caveat'],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[previous,HERE/'result.json',HERE/'audit.json',HERE/'manifest.json',HERE/'coverage.py']})
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n');print(report['actual_status_counts'])
if __name__=='__main__':main()
