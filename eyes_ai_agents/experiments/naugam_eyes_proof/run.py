import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
IMAGE='sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9'
SOLVER='/opt/kissat-proof/build/kissat';CHECKER='/opt/drat-trim'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,data):(HERE/name).write_text(json.dumps(data,indent=2)+'\n')

def invoke(tag,binary,args,outer,memory=16,proof=None):
    name='eyes-proof-n859-'+tag
    assert subprocess.run(['docker','inspect',name],capture_output=True).returncode!=0
    cmd=['docker','run','--name',name,'--cpus=1',f'--memory={memory}g',
         '--mount',f'type=bind,source={HERE/"inputs"},target=/input,readonly',
         '--mount',f'type=bind,source={HERE/"proofs"},target=/proof',
         '--entrypoint',binary,IMAGE]+args
    started=time.monotonic();stop=None;samples=[]
    with (HERE/(tag+'.log')).open('w')as stream:
        process=subprocess.Popen(cmd,stdout=stream,stderr=subprocess.STDOUT)
        save(tag+'_live.json',dict(container=name,args=cmd,client_pid=process.pid,started_unix=time.time()))
        while process.poll()is None:
            try:process.wait(timeout=min(20,max(.1,outer-(time.monotonic()-started))))
            except subprocess.TimeoutExpired:
                elapsed=time.monotonic()-started
                size=proof.stat().st_size if proof and proof.exists()else 0
                if elapsed>=outer or size>8*2**30:
                    stop='time'if elapsed>=outer else'proof_size'
                    subprocess.run(['docker','stop','--time','5',name],capture_output=True,timeout=20);process.wait(timeout=20);break
                stats=subprocess.run(['docker','stats','--no-stream','--format','{{json .}}',name],capture_output=True,text=True,timeout=15)
                samples.append(dict(seconds=elapsed,proof_bytes=size,stats=stats.stdout.strip()));save(tag+'_resources.json',samples)
                print('LIVE',tag,round(elapsed,1),'proofbytes',size,flush=True)
    container=json.loads(subprocess.check_output(['docker','inspect',name,'--format','{{json .}}'],text=True));assert not container['State']['Running']
    subprocess.run(['docker','rm',name],capture_output=True,timeout=15,check=True)
    out=dict(tag=tag,args=cmd,exitcode=process.returncode,seconds=time.monotonic()-started,external_stop=stop,container=container,samples=samples,log_sha256=sha(HERE/(tag+'.log')))
    save(tag+'_native.json',out);return out

def verified(tag,record):
    text=(HERE/(tag+'.log')).read_text()
    return record['exitcode']==0 and 's VERIFIED'in text and 'NOT VERIFIED'not in text

def main():
    for folder in ('inputs','proofs'):(HERE/folder).mkdir(exist_ok=True)
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0];assert image['Id']==IMAGE;save('image.json',image)
    tools=subprocess.check_output(['docker','run','--rm','--entrypoint','/bin/sh',IMAGE,'-c',
        'sha256sum /opt/kissat-proof/build/kissat /opt/drat-trim /opt/painless/solvers/cadical/test/cnf/drat-trim.c; find /opt/kissat-proof/src -type f -name "*.c" -o -type f -name "*.h" | sort | xargs sha256sum'],text=True)
    (HERE/'tool_hashes.txt').write_text(tools)
    assert tools.splitlines()[0].split()[0]=='5298fa13c07706aeb9fa4c41f20a6e77f0d9b7e089d84c2bd25fa2088a95cdce'
    assert tools.splitlines()[1].split()[0]=='18ecb7e6f9b36917f9aea11b3122873f4fced11498d318a945e38e38fcf85188'
    (HERE/'inputs/tiny_unsat.cnf').write_text('p cnf 1 2\n1 0\n-1 0\n')
    (HERE/'inputs/tiny_sat.cnf').write_text('p cnf 1 1\n1 0\n')
    bad=HERE/'proofs/invalid.drat';bad.write_bytes(b'a\x00')
    pre=[]
    pre.append(invoke('tiny_unsat',SOLVER,['--time=10','/input/tiny_unsat.cnf','/proof/tiny_unsat.drat'],30))
    assert pre[-1]['exitcode']==20
    pre.append(invoke('tiny_check',CHECKER,['/input/tiny_unsat.cnf','/proof/tiny_unsat.drat','-t','10'],30))
    assert verified('tiny_check',pre[-1])
    pre.append(invoke('tiny_sat',SOLVER,['--time=10','/input/tiny_sat.cnf'],30));assert pre[-1]['exitcode']==10
    pre.append(invoke('invalid_check',CHECKER,['/input/tiny_sat.cnf','/proof/invalid.drat','-t','10'],30))
    assert not verified('invalid_check',pre[-1])and pre[-1]['exitcode']!=0
    save('preflight.json',dict(status='PASS',cases=pre));print('PROOF PREFLIGHT PASS',flush=True)
    source=ROOT/'experiments/naugam_eyes_sat';schema=json.loads((source/'actual_schema.json').read_bytes())
    assert sha(source/'actual.cnf')==schema['cnf_sha256']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert schema['rows']==[raw['full'][n][1:]for n in raw['names']]
    assert schema['parameter']==[83,33,8,41]
    cnf=HERE/'inputs/actual.cnf';shutil.copyfile(source/'actual.cnf',cnf)
    proof=HERE/'proofs/actual.drat'
    assert not proof.exists(),'Do not overwrite or restart a prior proof attempt'
    certificate=invoke('actual_proof',SOLVER,['--unsat','--seed=0','--time=600','/input/actual.cnf','/proof/actual.drat'],660,proof=proof)
    check=None
    if certificate['exitcode']==20:
        assert 's UNSATISFIABLE'in(HERE/'actual_proof.log').read_text()
        check=invoke('actual_check',CHECKER,['/input/actual.cnf','/proof/actual.drat','-t','600'],660,memory=24)
    files=[p for p in HERE.iterdir()if p.is_file()and p.name!='result.json']+[corpus,source/'actual.cnf',cnf,proof]
    save('result.json',dict(image=IMAGE,proof_run=certificate,checker=check,verified=check is not None and verified('actual_check',check),proof_bytes=proof.stat().st_size,hashes={str(p.relative_to(ROOT)):sha(p)for p in files if p.exists()}))
    print('PROOF TERMINAL',certificate['exitcode'],'VERIFIED',check is not None and verified('actual_check',check),flush=True)

if __name__=='__main__':main()
