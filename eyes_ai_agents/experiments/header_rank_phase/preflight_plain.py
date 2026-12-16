import hashlib,itertools,json,random,threading,time
from pathlib import Path
import pysat,pysolvers
from pysat.solvers import Glucose3
from encoding import assignment,build,dimacs
from rup import verify
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def satisfies(ctx,values):return all(any(values[abs(l)]==(l>0) for l in c) for c in ctx['clauses'])
def oracle(rows,n,cap):
    for rest in itertools.permutations(range(1,n)):
        q=(0,)+rest;S={(q[c]-q[row[0]]-t)%n for row in rows for t,c in enumerate(row[1:])}
        if len(S)<=cap:return list(q),sorted(S)
    return None
def main():
    assert pysat.__version__=='1.9.dev17';counterchecks=0;cases=[];proofs=0
    for n in range(2,7):
        for cap in range(n+1):
            ctx=build([],n,cap)
            with Glucose3(bootstrap_with=ctx['clauses']) as solver:
                for bits in itertools.product((False,True),repeat=n):
                    answer=solver.solve(assumptions=[v if b else -v for v,b in zip(ctx['U'],bits)]);assert answer==(sum(bits)<=cap)
                    if answer:assert satisfies(ctx,assignment(ctx,[],list(range(n)),{i for i,b in enumerate(bits) if b}))
                    counterchecks+=1
    for n in (3,4,5):
        for j in range(32):
            rng=random.Random(179300+100*n+j);cap=2
            if j<16:
                q=rng.sample(list(range(n)),n);q=[(r-q[0])%n for r in q];C=[q.index(r) for r in range(n)];S=rng.sample(list(range(n)),cap);rows=[]
                for _ in range(2):h=rng.randrange(n);rows.append([h]+[C[(rng.choice(S)+q[h]+t)%n] for t in range(5)])
            else:rows=[[rng.randrange(n) for _ in range(6)] for _ in range(2)]
            truth=oracle(rows,n,cap);ctx=build(rows,n,cap)
            if truth:assert satisfies(ctx,assignment(ctx,rows,*truth))
            with Glucose3(bootstrap_with=ctx['clauses'],with_proof=True) as solver:
                answer=solver.solve();assert answer==(truth is not None)
                if answer:
                    values=set(solver.get_model());assert all(any(l in values for l in c) for c in ctx['clauses'])
                else:verify(ctx['variables'],ctx['clauses'],solver.get_proof());proofs+=1
            cases.append({'n':n,'j':j,'rows':rows,'cap':cap,'sat':truth is not None,'cnf_sha256':hashlib.sha256(dimacs(ctx)).hexdigest()})
    # Non-unit initial UNSAT proof, and a corrupt non-RUP addition.
    simple=[[1,2],[-1,2],[1,-2],[-1,-2]]
    with Glucose3(bootstrap_with=simple,with_proof=True) as solver:assert not solver.solve();proof=solver.get_proof();verify(2,simple,proof)
    try:verify(2,[[1,2]],['1 0','0']);raise RuntimeError('bad proof accepted')
    except AssertionError:pass
    import subprocess,sys
    tick=time.monotonic();proc=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/'probe_plain_hard.py')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        stdout,stderr=proc.communicate(timeout=.4)
        raise AssertionError('hard PHP unexpectedly finished')
    except subprocess.TimeoutExpired:
        proc.kill();stdout,stderr=proc.communicate(timeout=5)
    assert proc.poll() is not None and proc.returncode!=0 and 'SOLVE_ENTER' in stdout
    out={'status':'PASS_FACTORED_HEADER_PLAIN_PREFLIGHT','counter_assignments':counterchecks,'cases':cases,'tiny_unsat_proofs_checked':proofs,'nonunit_proof_lines':proof,'parent_timeout_seconds':.4,'parent_actual_seconds':time.monotonic()-tick,'parent_child_exit':proc.returncode,'parent_stdout':stdout,'parent_stderr':stderr,'native_sha256':sha(pysolvers.__file__),'pysat_version':pysat.__version__,'hashes':{n:sha(P/n) for n in ('PROTOCOL.md','encoding.py','rup.py','worker.py','preflight.py','preflight_plain.py','probe_plain_hard.py','worker_limited_failure.py','PREFLIGHT_EXIT_FAILURE.json','INTERRUPT_RESOLUTION.json','probe_interrupt.py')}}
    (P/'preflight_plain.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('cases','hashes')}))
if __name__=='__main__':main()