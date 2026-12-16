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
    name='eyes-proof-n860-'+tag
    assert subprocess.run(['docker','inspect',name],capture_output=True).returncode!=0
    cmd=['docker','run','--name',name,'--cpus=1',f'--memory={memory}g',
         '--mount',f'type=bind,source={ROOT/"experiments/naugam_eyes_proof/inputs"},target=/input,readonly',
         '--mount',f'type=bind,source={ROOT/"experiments/naugam_eyes_proof/proofs"},target=/proof,readonly',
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

