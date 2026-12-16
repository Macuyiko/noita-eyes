import hashlib,json,platform,sys,threading,time
from pathlib import Path
import pysat,pysolvers
from pysat.solvers import Glucose3
from encoding import build,dimacs
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    jobpath=Path(sys.argv[1]);job=json.loads(jobpath.read_text());assert pysat.__version__=='1.9.dev17'
    for n,h in job['bindings'].items():assert sha(P/n)==h
    outpath=P/job['output'];assert not outpath.exists();start=time.monotonic();ctx=build(job['prefix'],job['n'],job['cap']);cnfpath=P/(job['name']+'.cnf');cnfpath.write_bytes(dimacs(ctx));print(json.dumps({'event':'SOLVE_ENTER','name':job['name'],'cnf_sha256':sha(cnfpath),'variables':ctx['variables'],'clauses':len(ctx['clauses'])}),flush=True)
    with Glucose3(bootstrap_with=ctx['clauses'],with_proof=True) as solver:
        timer=threading.Timer(job['seconds'],solver.interrupt);timer.daemon=True;timer.start();tick=time.monotonic()
        try:answer=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        elapsed=time.monotonic()-tick;stats=solver.accum_stats();model=solver.get_model() if answer else None;proof=solver.get_proof() if answer is False else None
    out={'name':job['name'],'status':'SAT' if answer is True else ('UNSAT_UNVERIFIED' if answer is False else 'UNKNOWN_INTERRUPT'),'assignment':model,'seconds_solve':elapsed,'seconds_total':time.monotonic()-start,'statistics':stats,'cnf_sha256':sha(cnfpath),'variables':ctx['variables'],'clauses':len(ctx['clauses']),'job_sha256':sha(jobpath),'worker_sha256':sha(Path(__file__)),'encoding_sha256':sha(P/'encoding.py'),'native_sha256':sha(pysolvers.__file__),'pysat_version':pysat.__version__,'python':platform.python_version()}
    if proof is not None:
        size=sum(len(line)+1 for line in proof);out.update(proof_lines=len(proof),proof_bytes=size)
        if len(proof)<=200000 and size<=67108864:
            path=P/(job['name']+'.drup');path.write_text('\n'.join(proof)+'\n',encoding='ascii');out.update(proof_file=path.name,proof_sha256=sha(path))
        else:out['proof_status']='UNKNOWN_PROOF_BUDGET'
    outpath.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='assignment'}),flush=True)
if __name__=='__main__':main()
