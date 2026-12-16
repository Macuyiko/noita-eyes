import json
import subprocess
import threading
import time
from hashlib import sha256
from pathlib import Path
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,v):(HERE/name).write_text(json.dumps(v,indent=2)+'\n')

def main():
    native=json.loads((HERE/'actual.json').read_bytes());assert native['status']=='UNSAT_NATIVE'
    cnf=HERE/'actual.cnf';assert sha(cnf)==native['cnf_sha256']
    lines=cnf.read_text().splitlines();clauses=[list(map(int,line.split()))[:-1] for line in lines[1:]]
    start=time.monotonic()
    with Solver(name='g4',bootstrap_with=clauses,with_proof=True) as s:
        s.conf_budget(900000);timer=threading.Timer(180,s.interrupt);timer.daemon=True;timer.start()
        try:answer=s.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        report=dict(status='UNSAT' if answer is False else 'SAT' if answer is True else 'UNKNOWN',
                    seconds=time.monotonic()-start,stats=s.accum_stats(),cnf_sha256=sha(cnf))
        if answer is False:
            proof=s.get_proof();report['proof_lines']=len(proof)
            if len(proof)<=2000000:
                (HERE/'actual.drat').write_text('\n'.join(proof)+'\n',encoding='ascii')
                report['proof_sha256']=sha(HERE/'actual.drat')
            else:report['status']='UNKNOWN_PROOF_LINE_CAP'
    save('proof_producer.json',report)
    if report['status']=='UNSAT':
        checker=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe';start=time.monotonic()
        with (HERE/'proof_check.log').open('wb') as log:
            p=subprocess.run([str(checker),str(cnf),str(HERE/'actual.drat')],stdout=log,stderr=subprocess.STDOUT,timeout=300)
        text=(HERE/'proof_check.log').read_text(errors='replace')
        receipt=dict(exit_code=p.returncode,seconds=time.monotonic()-start,verified=p.returncode==0 and 's VERIFIED' in text,
                     checker_sha256=sha(checker),checker_source_sha256=sha(checker.with_suffix('.c')),
                     cnf_sha256=sha(cnf),proof_sha256=sha(HERE/'actual.drat'),log_sha256=sha(HERE/'proof_check.log'))
        save('proof_check.json',receipt);print(json.dumps(dict(producer=report,checker=receipt)))
    else:print(json.dumps(report))

if __name__=='__main__':main()
