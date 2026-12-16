import json
import subprocess
import threading
import time
from pathlib import Path
from hashlib import sha256
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def main():
    reports=[];checker=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
    for i in range(3):
        name=f'actual{i}';native=json.loads((HERE/(name+'.json')).read_bytes())
        if native['status']!='UNSAT_NATIVE':continue
        cnf=HERE/(name+'.cnf');assert sha(cnf)==native['cnf_sha256']
        clauses=[list(map(int,line.split()))[:-1] for line in cnf.read_text().splitlines()[1:]]
        started=time.monotonic()
        with Solver(name='g4',bootstrap_with=clauses,with_proof=True) as s:
            s.conf_budget(900000);timer=threading.Timer(180,s.interrupt);timer.daemon=True;timer.start()
            try:answer=s.solve_limited(expect_interrupt=True)
            finally:timer.cancel()
            producer=dict(status='UNSAT' if answer is False else 'SAT' if answer is True else 'UNKNOWN',
                          seconds=time.monotonic()-started,stats=s.accum_stats(),cnf_sha256=sha(cnf))
            if answer is False:
                proof=s.get_proof();producer['proof_lines']=len(proof)
                if len(proof)<=2000000:
                    path=HERE/(name+'.drat');path.write_text('\n'.join(proof)+'\n',encoding='ascii')
                    producer['proof_sha256']=sha(path)
                else:producer['status']='UNKNOWN_PROOF_LINE_CAP'
        save(name+'.producer.json',producer)
        if producer['status']!='UNSAT':reports.append(dict(name=name,producer=producer));continue
        started=time.monotonic();logpath=HERE/(name+'.check.log')
        with logpath.open('wb') as log:
            p=subprocess.run([str(checker),str(cnf),str(path)],stdout=log,stderr=subprocess.STDOUT,
                             timeout=300,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        text=logpath.read_text(errors='replace')
        check=dict(exit_code=p.returncode,verified=p.returncode==0 and 's VERIFIED' in text,
                   seconds=time.monotonic()-started,checker_sha256=sha(checker),
                   checker_source_sha256=sha(checker.with_suffix('.c')),cnf_sha256=sha(cnf),
                   proof_sha256=sha(path),log_sha256=sha(logpath))
        save(name+'.check.json',check);reports.append(dict(name=name,producer=producer,checker=check))
    save('proofs.json',reports);print(json.dumps(reports))

if __name__=='__main__':main()
