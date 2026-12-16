import hashlib,itertools,json,subprocess,sys,time
from pathlib import Path
import pysat,pysolvers
from pysat.solvers import Minisat22
from encoding import build,assignment,dimacs
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert pysat.__version__=='1.9.dev17';prior=json.loads((P.parent/'header_rank_phase/preflight.json').read_text());counterchecks=0;newhashes=[]
    for n in range(2,7):
        for cap in range(n+1):
            ctx=build([],n,cap)
            with Minisat22(bootstrap_with=ctx['clauses'],with_proof=False) as solver:
                for bits in itertools.product((False,True),repeat=n):assert solver.solve(assumptions=[v if b else -v for v,b in zip(ctx['U'],bits)])==(sum(bits)<=cap);counterchecks+=1
    for c in prior['cases']:
        ctx=build(c['rows'],c['n'],c['cap']);newhashes.append({'n':c['n'],'j':c['j'],'cnf_sha256':hashlib.sha256(dimacs(ctx)).hexdigest()})
        with Minisat22(bootstrap_with=ctx['clauses'],with_proof=False) as solver:
            answer=solver.solve();assert answer==c['sat']
            if answer:values=set(solver.get_model());assert all(any(l in values for l in clause) for clause in ctx['clauses'])
    tick=time.monotonic();proc=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/'hard_smoke.py')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:stdout,stderr=proc.communicate(timeout=1);raise AssertionError('hard PHP finished')
    except subprocess.TimeoutExpired:proc.kill();stdout,stderr=proc.communicate(timeout=5)
    assert proc.poll() is not None and proc.returncode!=0 and 'SOLVE_ENTER' in stdout
    out={'status':'PASS_LOCAL_COUNTER_PREFLIGHT','new_schema_hashes':newhashes,'counter_assignments':counterchecks,'structural_cases':len(prior['cases']),'prior_fixture_sha256':sha(P.parent/'header_rank_phase/preflight.json'),'native_sha256':sha(pysolvers.__file__),'pysat_version':pysat.__version__,'hard_smoke':{'returncode':proc.returncode,'stdout':stdout,'stderr':stderr,'requested_seconds':1,'actual_seconds':time.monotonic()-tick,'reaped':True},'code':{n:sha(P/n) for n in ('PROTOCOL.md','encoding.py','worker.py','hard_smoke.py','preflight.py')}};(P/'preflight.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
