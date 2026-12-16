"""Audit completed cases while the one frozen GPU campaign continues.

Reuse the already completed eight-case calibration audit; new cases call the
same independent checker. Final merge validates every reused artifact binding
and runs the checker's experiment-level gates/comparisons/negative checks.
No search, tuning, source generation, GPU import, or producer change here.
"""
import json,sys,time
from collections import Counter
from pathlib import Path
import check
HERE=check.HERE;OUT=check.OUT
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def bindings(folder):
    r=check.read(folder/'result.json');paths={str(folder/'result.json'):check.sha(folder/'result.json')}
    for name,expected in r['hashes'].items():
        path=folder/name;assert check.sha(path)==expected;paths[str(path)]=expected
    inp=check.read(folder/'input.json')
    for field in ['positions_npy','model_npz','model_json']:
        path=Path(inp[field]);paths[str(path)]=check.sha(path)
    for name,expected in r['fit']['code'].items():
        path=HERE/name;assert check.sha(path)==expected;paths[str(path)]=expected
    return paths
def store(folder,detail,coverage,origin):
    receipt=dict(status='PASS',case=detail['case'],detail=detail,coverage=dict(coverage),origin=origin,checker_sha256=check.sha(HERE/'check.py'),driver_sha256=check.sha(HERE/'audit_live.py'),preparation_sha256=check.sha(OUT/'preparation.json'),artifact_bindings=bindings(folder))
    save(folder/'independent_audit.json',receipt)
def load(folder):
    r=check.read(folder/'independent_audit.json')
    assert r['status']=='PASS' and r['checker_sha256']==check.sha(HERE/'check.py') and r['driver_sha256']==check.sha(HERE/'audit_live.py')
    assert r['preparation_sha256']==check.sha(OUT/'preparation.json')
    for path,expected in r['artifact_bindings'].items():assert check.sha(path)==expected
    assert r['artifact_bindings']==bindings(folder)
    return r
def main():
    prep=check.read(OUT/'preparation.json');prior=check.read(OUT/'calibration_audit.json')
    assert prior['check_sha256']==check.sha(HERE/'check.py')
    # The prior run called audit_candidate for each of these8cases, with the
    # identical checker. Producer results are complete/write-once and all their
    # bound files are hash-checked again when attaching/reusing these receipts.
    for d in prior['details']:
        folder=OUT/d['case']
        if not (folder/'independent_audit.json').exists():
            coverage=dict(literal_rank_cells=d['literal_rank_cells'],full_profile_scores=2*d['valid_candidates']+2048)
            store(folder,d,coverage,dict(kind='completed_calibration_audit',path='calibration_audit.json',sha256=check.sha(OUT/'calibration_audit.json')))
    started=time.monotonic()
    while True:
        completed=sorted(OUT.glob('*/*/result.json'))
        for path in completed:
            folder=path.parent
            if (folder/'independent_audit.json').exists():continue
            counts=Counter();detail=check.audit_candidate(folder,check.read(OUT/'models'/f'{folder.parent.name}.json'),prep,counts)
            store(folder,detail,counts,dict(kind='audit_candidate_full_call'))
            print('AUDIT_COMPLETE',detail['case'],flush=True)
        if (OUT/'index.json').exists():break
        if time.monotonic()-started>3600:raise TimeoutError('Auditor-only observation budget; GPU worker untouched')
        time.sleep(5)
    original=check.audit_candidate;used={}
    def reuse(folder,metadata,preparation,counters):
        r=load(folder);counters.update(r['coverage']);used[r['case']]=check.sha(folder/'independent_audit.json');return r['detail']
    check.audit_candidate=reuse
    try:check.main()
    finally:check.audit_candidate=original
    save(OUT/'audit_reuse_receipt.json',dict(status='PASS',audit_sha256=check.sha(OUT/'audit.json'),checker_sha256=check.sha(HERE/'check.py'),driver_sha256=check.sha(HERE/'audit_live.py'),reused_case_audits=used,seconds=time.monotonic()-started,scope='Case audits revalidated by exact artifact/code/model hashes; experiment-level checks/negative tests executed by original checker main.'))
if __name__=='__main__':main()
