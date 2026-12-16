"""Extend immutable prior coverage; never silently retry or exclude UNKNOWN."""
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    prior_path=ROOT/'experiments/naugam_scan_block02/coverage.json';previous=json.loads(prior_path.read_bytes())
    for path,value in previous['hashes'].items():assert sha(ROOT/path)==value,path
    result=json.loads((HERE/'result.json').read_bytes());manifest=json.loads((HERE/'manifest.json').read_bytes())
    assert len(result['outcomes'])==4 or any(row['kind']=='actual'and row['native']['status']=='SATISFIABLE'for row in result['outcomes'])
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    rows={row['parameter']['s']:row for row in previous['included_cases']}
    targets={r['parameter']['s']for r in result['outcomes']}
    assert targets<={5,6}and all(rows[s]['actual_status']=='UNRUN'and rows[s]['control_status']=='UNRUN'for s in targets)
    for row in result['outcomes']:
        s=row['parameter']['s'];assert rows[s]['parameter']==row['parameter']
        rows[s][row['kind']+'_status']=row['native']['status'];rows[s]['experiment']='N868'
    report=dict(model=previous['model'],actual_status_counts=dict(Counter(row['actual_status']for row in rows.values())),
        included_cases=list(rows.values()),remaining_order=[row['parameter']for row in rows.values()if row['actual_status']=='UNRUN'],
        body_frame=previous['body_frame'],caveat=previous['caveat'],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'result.json',HERE/'manifest.json',HERE/'coverage.py',prior_path]})
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n');print(report['actual_status_counts'])

if __name__=='__main__':main()
