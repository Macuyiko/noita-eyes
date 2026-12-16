import json
import encode,check
from encode import HERE,ROOT,sha,build,write,values,verify_clauses
from oracle import scan_cnf,physical_model

def main():
    assert not(HERE/'preflight.json').exists()
    old=json.loads((check.PARENT/'preflight.json').read_bytes());cases=[]
    for rec in old['cases']:
        tag=rec['tag'];c,z=build(rec['rows'],rec['parameter']);write(tag,c,z)
        cases.append(rec)
    # Keep the known83 resync prefix as an explicit positive; its source key
    # is read from the parent-returned assignment, not generated/fitted anew.
    tag='sharp83';oldz=json.loads((check.PARENT/(tag+'_schema.json')).read_bytes())
    from unique_oracle import physical_model as previous
    oldtruth=(check.PARENT/(tag+'_known.bin')).read_bytes();physical=previous(oldz,oldtruth)
    c,z=build(oldz['rows'],oldz['parameter']);write(tag,c,z);truth=values(z,physical['key'],physical['inputs'])
    verify_clauses(c.clauses,truth);physical_model(z,truth);(HERE/(tag+'_known.bin')).write_bytes(truth)
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PREPARED',cases=cases,sharp83=check.exact(tag)),indent=2)+'\n')
    report=check.small();report.update(cases=cases,sharp83=check.exact(tag),hashes={str(p.relative_to(ROOT)):sha(p)for p in HERE.glob('tiny*.cnf')})
    (HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='cases'}))
if __name__=='__main__':main()
