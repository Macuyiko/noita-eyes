import hashlib,json,subprocess,threading,time
from pathlib import Path
import pysat
from pysat.solvers import Solver
import cnf
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
inp=json.loads((HERE/'inputs.json').read_bytes())
trim=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe';assert trim.is_file()
domain=json.loads((HERE/'domains_result.json').read_bytes());assert all(x['status']=='INFEASIBLE' for x in domain['records'])
for name in ['source0','source1']:
    m=cnf.build(inp[name]['full']);v=cnf.assignment(m,inp[name]['key']['readout'])
    assert all(any(v[abs(x)]==(x>0) for x in clause) for clause in m['clauses'])
records=[]
for name in ['actual','control']:
    m=cnf.build(inp[name]['full']);path=HERE/(name+'_domains.cnf');path.write_text(cnf.dimacs(m))
    start=time.monotonic()
    with Solver(name='g4',bootstrap_with=m['clauses'],with_proof=True) as solver:
        timer=threading.Timer(120,solver.interrupt);timer.start()
        try:status=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        proof=solver.get_proof() if status is False else []
        rec=dict(name=name,status=status,solve_seconds=time.monotonic()-start,stats=solver.accum_stats(),variables=m['top'],clauses=len(m['clauses']))
    pp=HERE/(name+'_domains.drup');pp.write_text('\n'.join(proof)+'\n')
    rec['proof_lines']=len(proof)
    if status is False:
        before=time.monotonic();p=subprocess.run([str(trim),str(path),str(pp)],capture_output=True,text=True,timeout=60)
        log=HERE/(name+'_proof_check.log');log.write_text(p.stdout+p.stderr)
        rec.update(check_exit=p.returncode,verified=p.returncode==0 and 'VERIFIED' in p.stdout,check_seconds=time.monotonic()-before)
        assert rec['verified']
    records.append(rec);print(json.dumps(rec),flush=True)
paths=[HERE/p for p in ['CERTIFY_PLAN.md','cnf.py','prove.py','inputs.json','domains_result.json']]+[trim]
for name in ['actual','control']:paths += [HERE/(name+'_domains.cnf'),HERE/(name+'_domains.drup'),HERE/(name+'_proof_check.log')]
out=dict(records=records,pysat_version=pysat.__version__,hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
(HERE/'proof_result.json').write_text(json.dumps(out,indent=2)+'\n')
