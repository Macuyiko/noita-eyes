import hashlib,json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    previous=ROOT/'experiments/naugam_opening_s12/coverage.json';old=json.loads(previous.read_bytes())
    for p,value in old['hashes'].items():assert sha(ROOT/p)==value,p
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());manifest=json.loads((HERE/'manifest.json').read_bytes())
    assert audit['status']=='PASS'and manifest['previous_coverage_sha256']==sha(previous)
    assert old['remaining_order'][0]==dict(d=28,s=13)
    rows=old['included_cases'];target=next(r for r in rows if r['parameter']==dict(d=28,s=13))
    assert target['actual_status']==target['control_status']=='UNRUN'
    assert len(result['outcomes'])==2
    for rec in result['outcomes']:target[rec['kind']+'_status']=rec['native']['status']
    target.update(experiment='N890',proof_checked=False,encoding='physical_plus_opening_and_nested_word_core',
        control_seed=890000,control_matches_first54=True,control_existence_check_pass=target['control_status']=='SATISFIABLE')
    report=dict(model=old['model'],actual_status_counts=dict(Counter(r['actual_status']for r in rows)),
        control_status_counts=dict(Counter(r['control_status']for r in rows)),included_cases=rows,
        remaining_order=[r['parameter']for r in rows if r['actual_status']=='UNRUN'],
        unresolved_actual_attempts=[r['parameter']for r in rows if r['actual_status']=='UNKNOWN'],
        body_frame=old['body_frame'],caveat=old['caveat'],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[previous,HERE/'result.json',HERE/'audit.json',HERE/'manifest.json',HERE/'coverage.py']})
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n');print(report['actual_status_counts'])
if __name__=='__main__':main()
