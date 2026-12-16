import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def native_check(record,memory):
    c=record['container'];assert not c['State']['Running']
    assert c['Image']==IMAGE
    assert c['HostConfig']['NanoCpus']==10**9 and c['HostConfig']['Memory']==memory*2**30
    mounts={m['Destination']:m for m in c['Mounts']}
    assert set(mounts)=={'/input','/proof'}and not mounts['/input']['RW']and mounts['/proof']['RW']
    assert sha(HERE/(record['tag']+'.log'))==record['log_sha256']

IMAGE='sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9'
def main():
    result=json.loads((HERE/'result.json').read_bytes());assert result['image']==IMAGE
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    source=ROOT/'experiments/naugam_eyes_sat';old=json.loads((source/'audit.json').read_bytes());assert old['status']=='PASS'
    for path,value in old['hashes'].items():assert sha(ROOT/path)==value,path
    assert old['cases'][0]['status']=='UNSATISFIABLE'and old['cases'][1]['key_equal']and old['cases'][1]['input_matches']==1027
    schema=json.loads((source/'actual_schema.json').read_bytes())
    assert sha(HERE/'inputs/actual.cnf')==sha(source/'actual.cnf')==schema['cnf_sha256']
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())
    assert sum(len(raw['full'][n])for n in raw['names'])==1036
    assert schema['rows']==[raw['full'][n][1:]for n in raw['names']]and sum(map(len,schema['rows']))==1027
    assert schema['parameter']==[83,33,8,41]
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for r in pre['cases']:native_check(r,16);assert not r['external_stop']and not r['container']['State']['OOMKilled']
    assert [r['exitcode']for r in pre['cases'][:3]]==[20,0,10]
    assert pre['cases'][3]['exitcode']!=0
    assert 's VERIFIED'in(HERE/'tiny_check.log').read_text()
    assert 's NOT VERIFIED'in(HERE/'invalid_check.log').read_text()
    for name,want in [('tiny_unsat',False),('tiny_sat',True)]:
        clauses=[[int(v)for v in line.split()[:-1]]for line in(HERE/'inputs'/(name+'.cnf')).read_text().splitlines()if not line.startswith('p')]
        sat=any(all(any(bool(bit)==(v>0)for v in cl)for cl in clauses)for bit in (0,1))
        assert sat==want
    solver=result['proof_run'];native_check(solver,16)
    args=solver['args'];assert '--unsat'in args and '--seed=0'in args and '--time=600'in args
    checker=result['checker'];verified=False
    if checker:
        native_check(checker,24)
        log=(HERE/'actual_check.log').read_text()
        verified=checker['exitcode']==0 and 's VERIFIED'in log and 'NOT VERIFIED'not in log
    assert result['verified']==verified
    if verified:
        assert solver['exitcode']==20 and 's UNSATISFIABLE'in(HERE/'actual_proof.log').read_text()
        assert not solver['external_stop']and not checker['external_stop']
        assert not solver['container']['State']['OOMKilled']and not checker['container']['State']['OOMKilled']
    proof=HERE/'proofs/actual.drat';assert proof.stat().st_size==result['proof_bytes']
    audit=dict(status='PASS',proof_verified=verified,source_cnf_sha256=sha(source/'actual.cnf'),proof_sha256=sha(proof),proof_bytes=proof.stat().st_size,
        proof_seconds=solver['seconds'],checker_seconds=checker['seconds']if checker else None,
        scope='p83 D33 rightS8 contiguous K<=41; same arbitrary reset root; raw[1:] each panel; no PT equalities',
        historical_solution=False,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'TRANSLATION.md',HERE/'result.json',source/'audit.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
