import hashlib,json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    previous=ROOT/'experiments/naugam_core_block14/coverage.json';old=json.loads(previous.read_bytes())
    for p,v in old['hashes'].items():assert sha(ROOT/p)==v,p
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    rows=old['included_cases'];target=next(r for r in rows if r['parameter']==dict(d=34,s=7))
    snapshot=json.loads(json.dumps(target));assert snapshot['experiment']=='N880'and snapshot['actual_status']=='UNKNOWN'
    snapshot.update(evidence='experiments/naugam_fixed_origin_s7/RESULTS.md',control_seed=827000)
    statuses={r['kind']:r['native']['status']for r in result['outcomes']};assert set(statuses)=={'actual','control'}
    attempt=dict(experiment='N892',actual_status=statuses['actual'],control_status=statuses['control'],proof_checked=False,
        encoding='N890opening_and_nested_word_channels',control_seed=892000,evidence='experiments/naugam_core_s7_revisit/RESULTS.md')
    target.update(experiment='N892',actual_status=statuses['actual'],control_status=statuses['control'],proof_checked=False,
        encoding=attempt['encoding'],control_seed=892000,control_matches_first54=True,
        control_existence_check_pass=statuses['control']=='SATISFIABLE',attempts=[snapshot,attempt])
    report=dict(model=old['model'],actual_status_counts=dict(Counter(r['actual_status']for r in rows)),
        control_status_counts=dict(Counter(r['control_status']for r in rows)),included_cases=rows,
        remaining_order=[r['parameter']for r in rows if r['actual_status']=='UNRUN'],
        unresolved_actual_attempts=[r['parameter']for r in rows if r['actual_status']=='UNKNOWN'],
        historical_unknown_attempts_preserved=[dict(parameter=dict(d=34,s=7),attempt=snapshot)],
        body_frame=old['body_frame'],caveat=old['caveat'],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[previous,HERE/'result.json',HERE/'audit.json',HERE/'manifest.json',HERE/'coverage.py']})
    assert len(report['remaining_order'])==len(old['remaining_order'])
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n');print(report['actual_status_counts'])
if __name__=='__main__':main()
