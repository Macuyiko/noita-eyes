import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/ordered_unsat_proof'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    start=time.monotonic();receipt=json.loads((HERE/'actual.native.json').read_bytes())
    proof=HERE/'actual.drup.gz';assert sha(proof)==receipt['proof_sha256']
    bad=subprocess.run([str(OLD/'drat-trim.exe'),str(OLD/'invalid.cnf'),str(OLD/'invalid.drat')],capture_output=True,text=True,timeout=30)
    assert not any(line.strip()=='s VERIFIED' for line in bad.stdout.splitlines())
    plain=HERE/'actual.drup'
    with gzip.open(proof,'rb') as src,plain.open('wb') as dst:
        while chunk:=src.read(1024*1024):dst.write(chunk)
    native=time.monotonic()
    try:
        p=subprocess.run([str(OLD/'drat-trim.exe'),str(OLD/'actual.cnf'),str(plain)],capture_output=True,text=True,timeout=300)
        log=p.stdout+p.stderr;verified=any(line.strip()=='s VERIFIED' for line in p.stdout.splitlines());code=p.returncode;status='VERIFIED_DRAT_UNSAT' if verified else 'CHECKER_REJECTED'
    except subprocess.TimeoutExpired as e:
        log=str(e.stdout or '')+str(e.stderr or '');verified=False;code=None;status='UNKNOWN_CHECK_BUDGET'
    (HERE/'native_checker.log').write_text(log,encoding='utf-8')
    out=dict(status=status,verified=verified,exit_code=code,native_seconds=time.monotonic()-native,seconds=time.monotonic()-start,
             proof_gzip_sha256=sha(proof),proof_plain_sha256=sha(plain),cnf_sha256=sha(OLD/'actual.cnf'),
             checker_sha256=sha(OLD/'drat-trim.exe'),checker_source_sha256=sha(OLD/'drat-trim.c'),log_sha256=sha(HERE/'native_checker.log'),
             script_sha256=sha(Path(__file__)),false_empty_proof_rejected=True)
    (HERE/'native_check.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
