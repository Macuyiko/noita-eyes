import concurrent.futures
import hashlib
import json
import subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXP=HERE.parent
TRACK=EXP/'naugam_width41_tracks'
def load(f):return json.loads(f.read_text())
def sha(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def solve(job):
    q,kind=job
    proof=kind=='proof'
    image=load(EXP/('naugam_checked_included/result.json' if proof else 'naugam_painless_tracks/audit.json'))['image']
    script=(TRACK/'solve.sh').read_text().replace('/out/q$q.header','/src/q$q.header').replace('/out/q$q.units','/src/q$q.units').replace(' 240 /opt',' 600 /opt')
    if not proof:
        script=script.split('rc=0')[0]+'exec timeout 145 /opt/painless/build/release/painless_release -c=4 -solver=k -shr-strat=1 -gshr-strat=-1 -v=1 -t=120 /tmp/case.cnf\n'
    cmd=['docker','run','--rm','--name',f'eyes-n1016-{kind}{q}',f'--cpus={1 if proof else 4}',f'--memory={5 if proof else 9}g']
    for src,dst in [(TRACK,'src'),(EXP/'naugam_second_head_proofs/base','case'),(EXP/'three_slot_lrat','tools'),(HERE,'out')]:
        cmd+=['--mount',f'type=bind,source={src},target=/{dst}'+(',readonly' if dst!='out' else '')]
    cmd+=['--entrypoint','/bin/sh',image,'-c',script,'sh',str(q)]
    log=HERE/f'{kind}{q}.log'
    with log.open('wb') as s:rc=subprocess.run(cmd,stdout=s,stderr=subprocess.STDOUT).returncode
    txt=log.read_text()
    cnf=load(TRACK/f'q{q}.json')['cnf_sha256']
    assert txt.startswith(cnf)
    verified=proof and rc==20 and txt.count('s VERIFIED')==2 and 'verify_exit 20' in txt
    rec=dict(q=q,solver=kind,rc=rc,verified=verified,cnf_sha256=cnf,log_sha256=sha(log),proof_sha256=sha(HERE/f'q{q}.lrat') if verified else None,image=image)
    (HERE/f'{kind}{q}.json').write_text(json.dumps(rec,indent=2))
    print(q,kind,rc,verified,flush=True)
    return rec
if __name__=='__main__':
    qs=load(TRACK/'audit.json')['open41']
    assert sorted(qs)==[2,13,14,35]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        records=list(pool.map(solve,[(q,k) for q in [13,14,2,35] for k in ['portfolio','proof']]))
    (HERE/'result.json').write_text(json.dumps(records,indent=2))
