"""Record native case coverage, keeping UNKNOWN and UNRUN distinct."""
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    result=json.loads((HERE/'result.json').read_bytes());manifest=json.loads((HERE/'manifest.json').read_bytes())
    assert len(result['outcomes'])==4 or any(row['kind']=='actual'and row['native']['status']=='SATISFIABLE'for row in result['outcomes'])
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    rows={p['s']:dict(parameter=p,actual_status='UNRUN',control_status='UNRUN',proof_checked=False)for p in manifest['candidates']}
    inputs=[HERE/'result.json',HERE/'manifest.json',HERE/'coverage.py']
    for s,folder,id in [(8,'naugam_eyes_included','N862'),(11,'naugam_eyes_included3011','N863')]:
        path=ROOT/'experiments'/folder/'audit.json';report=json.loads(path.read_bytes());assert report['status']=='PASS'
        for name,value in report['hashes'].items():assert sha(ROOT/name)==value,name
        assert report['cases'][0]['tag']=='actual'and report['cases'][1]['tag']=='control'
        rows[s].update(actual_status=report['cases'][0]['status'],control_status=report['cases'][1]['status'],experiment=id)
        inputs.append(path)
    for outcome in result['outcomes']:
        s=outcome['parameter']['s'];assert rows[s]['parameter']==outcome['parameter']
        rows[s][outcome['kind']+'_status']=outcome['native']['status'];rows[s]['experiment']='N866'
    report=dict(model='p83 K41 common reset before raw0; full1036; no PT ties; D+rightS=41',
        actual_status_counts=dict(Counter(r['actual_status']for r in rows.values())),
        included_cases=list(rows.values()),remaining_order=[r['parameter']for r in rows.values()if r['actual_status']=='UNRUN'],
        body_frame='Not expanded in N866; only S8/S11 previously run in N858/N861.',
        caveat='Native UNSAT without a checked certificate is qualified evidence; UNKNOWN is unresolved; UNRUN is no evidence. K41 maximum universal-no-double scope only.',
        hashes={str(p.relative_to(ROOT)):sha(p)for p in inputs})
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n');print(report['actual_status_counts'])

if __name__=='__main__':main()
