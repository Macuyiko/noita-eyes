"""Direct LRAT certification of the hash-pinned N862 ordinary-header CNF."""
import hashlib
import json
from pathlib import Path
import subprocess
import time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/'experiments/naugam_eyes_included'
TOOLS=ROOT/'experiments/three_slot_lrat'
IMAGE=json.loads((TOOLS/'staged.json').read_text())['command'][-2]
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
name='eyes-n1010-included-lrat'
def docker_call(*args,**opts):
    return subprocess.run(['docker',*args],**opts)
def main():
    file=OLD/'inputs/actual.cnf'
    assert sha(file)==sha(OLD/'actual.cnf')==json.loads((OLD/'result.json').read_text())['hashes'][str((OLD/'actual.cnf').relative_to(ROOT))]
    mounts=['--mount',f'type=bind,source={OLD}/inputs,target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--mount',f'type=bind,source={HERE},target=/job,readonly']
    cmd=['run','--name',name,'--cpus=1','--memory=20g',*mounts,'--entrypoint','/bin/sh',IMAGE,'/job/prove.sh']
    start=time.monotonic()
    with (HERE/'proof.log').open('wb') as log:
        job=docker_call(*cmd,stdout=log,stderr=subprocess.STDOUT,timeout=820)
    data=(HERE/'proof.log').read_text(errors='replace')
    result=dict(exit=job.returncode,seconds=time.monotonic()-start,image=IMAGE,cnf_sha256=sha(file),checker_sha256=sha(TOOLS/'lrat-trim'),corpus_sha256=sha(ROOT/'data/corpus.json'),verified=False)
    if job.returncode==20 and 's VERIFIED' in data:
        docker_call('cp',name+':/tmp/refutation.lrat',str(HERE/'refutation.lrat'),check=True,timeout=180)
        result['proof_sha256']=sha(HERE/'refutation.lrat')
        assert result['proof_sha256']+'  /tmp/refutation.lrat' in data
        with (HERE/'recheck.log').open('wb') as log:
            check=docker_call('run','--rm',*mounts,'--entrypoint','/tools/lrat-trim',IMAGE,'/case/actual.cnf','/job/refutation.lrat',stdout=log,stderr=subprocess.STDOUT,timeout=180)
        assert check.returncode==20 and 's VERIFIED' in (HERE/'recheck.log').read_text()
        result['verified']=True
    (HERE/'result.json').write_text(json.dumps(result,indent=2))
    print(result,flush=True)
if __name__=='__main__':
    main()

