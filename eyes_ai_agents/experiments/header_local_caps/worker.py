import hashlib,json,platform,sys,time
from pathlib import Path
import pysat,pysolvers
from pysat.solvers import Minisat22
from encoding import build,dimacs
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    jobpath=Path(sys.argv[1]);job=json.loads(jobpath.read_text());assert pysat.__version__=='1.9.dev17'
    for n,h in job['bindings'].items():assert sha(P/n)==h
    outpath=P/job['output'];assert not outpath.exists();started=time.monotonic();ctx=build(job['prefix'],job['n'],job['cap']);cnf=P/(job['name']+'.cnf');cnf.write_bytes(dimacs(ctx));print(json.dumps({'event':'SOLVE_ENTER','name':job['name'],'time':time.monotonic(),'cnf_sha256':sha(cnf),'variables':ctx['variables'],'clauses':len(ctx['clauses'])}),flush=True)
    with Minisat22(bootstrap_with=ctx['clauses'],with_proof=False) as solver:
        tick=time.monotonic();answer=solver.solve();elapsed=time.monotonic()-tick;model=solver.get_model() if answer else None;stats=solver.accum_stats()
    out={'name':job['name'],'status':'SAT' if answer else 'UNSAT_UNVERIFIED','assignment':model,'statistics':stats,'seconds_solve':elapsed,'seconds_total':time.monotonic()-started,'job_sha256':sha(jobpath),'cnf_sha256':sha(cnf),'variables':ctx['variables'],'clauses':len(ctx['clauses']),'worker_sha256':sha(Path(__file__)),'encoding_sha256':sha(P/'encoding.py'),'native_sha256':sha(pysolvers.__file__),'pysat_version':pysat.__version__,'python':platform.python_version()};outpath.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='assignment'}),flush=True)
if __name__=='__main__':main()
