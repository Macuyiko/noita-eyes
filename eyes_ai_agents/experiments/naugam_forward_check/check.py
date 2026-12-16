import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
IMAGE='sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def accepted(record):
    log=(HERE/(record['tag']+'.log')).read_text()
    return record['exitcode']==0 and 's VERIFIED'in log and 'NOT VERIFIED'not in log and 'TIMEOUT'not in log
def check_native(record):
    c=record['container'];assert c['Image']==IMAGE and not c['State']['Running']
    assert c['HostConfig']['NanoCpus']==10**9 and c['HostConfig']['Memory']==24*2**30
    mounts={m['Destination']:m for m in c['Mounts']};assert set(mounts)=={'/input','/proof'}
    assert all(not m['RW']for m in mounts.values())
    assert '-f'in record['args']
    assert sha(HERE/(record['tag']+'.log'))==record['log_sha256']

def main():
    result=json.loads((HERE/'result.json').read_bytes());assert result['image']==IMAGE
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    source=ROOT/'experiments/naugam_eyes_proof';old=json.loads((source/'audit.json').read_bytes())
    assert old['status']=='PASS'and not old['proof_verified']
    for path,value in old['hashes'].items():assert sha(ROOT/path)==value,path
    assert sha(source/'inputs/actual.cnf')==old['source_cnf_sha256']
    assert sha(source/'proofs/actual.drat')==old['proof_sha256']
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    assert [r['tag']for r in pre['cases']]==['tiny_forward','invalid_forward']
    for r in pre['cases']:check_native(r)
    assert accepted(pre['cases'][0])and not accepted(pre['cases'][1])and pre['cases'][1]['exitcode']!=0
    check_native(result['checker']);verified=accepted(result['checker']);assert verified==result['proof_verified']
    if verified:assert not result['checker']['external_stop']and not result['checker']['container']['State']['OOMKilled']
    report=dict(status='PASS',proof_verified=verified,checker_seconds=result['checker']['seconds'],
        original_cnf_sha256=old['source_cnf_sha256'],original_proof_sha256=old['proof_sha256'],
        scope='D33/rightS8 p83 contiguous K<=41 common arbitrary reset root raw[1:] model; no plaintext equalities',
        historical_solution=False,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',source/'audit.json',source/'TRANSLATION.md']})
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
