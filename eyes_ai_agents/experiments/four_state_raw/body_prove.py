import hashlib,json,subprocess,threading,time
from pathlib import Path
import pysat
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
inp=json.loads((HERE/'inputs.json').read_bytes());rows=inp['actual']['full']
native=json.loads((HERE/'cap_scope_result.json').read_bytes());assert native['status']=='INFEASIBLE'
rows={n:row[1:] for n,row in rows.items()}
assert sum(map(len,rows.values()))==1027
pairs=sorted({(x,y) for row in rows.values() for x,y in zip(row,row[1:])})
assert set(pairs)=={(x,y) for original in inp['control']['full'].values() for row in [original[1:]] for x,y in zip(row,row[1:])}
bad=[(x,y) for x in range(1,15) for y in range(1,15) if x&y==y]
clauses=[]
def var(c,mask):return c*14+mask
for c in range(83):
    clauses.append([var(c,mask) for mask in range(1,15)])
    for x in range(1,15):
        for y in range(x+1,15):clauses.append([-var(c,x),-var(c,y)])
for c,d in pairs:
    for x,y in bad:clauses.append([-var(c,x),-var(d,y)])
top=83*14
for name in ['source0','source1']:
    read=inp[name]['key']['readout'];D={c:sum(1<<s for s in range(4) if c in read[s]) for c in range(83)}
    assert all(1<=D[c]<=14 for c in D)
    assert all(D[y]&~D[x] for row in inp[name]['full'].values() for x,y in zip(row,row[1:]))
path=HERE/'body.cnf';path.write_text(f'p cnf {top} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
start=time.monotonic()
with Solver(name='g4',bootstrap_with=clauses,with_proof=True) as solver:
    timer=threading.Timer(120,solver.interrupt);timer.start()
    try:status=solver.solve_limited(expect_interrupt=True)
    finally:timer.cancel()
    proof=solver.get_proof() if status is False else []
    rec=dict(status=status,seconds=time.monotonic()-start,stats=solver.accum_stats(),variables=top,clauses=len(clauses),proof_lines=len(proof))
    if status is True:rec['model']=solver.get_model()
pp=HERE/'body.drup';pp.write_text('\n'.join(proof)+'\n')
trim=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
if status is False:
    p=subprocess.run([str(trim),str(path),str(pp)],capture_output=True,text=True,timeout=60)
    (HERE/'body_proof_check.log').write_text(p.stdout+p.stderr)
    rec.update(check_exit=p.returncode,verified=p.returncode==0 and 's VERIFIED' in p.stdout)
paths=[HERE/p for p in ['BODY_PROOF_PLAN.md','body_prove.py','inputs.json','cap_scope_result.json','body.cnf','body.drup']]+[trim]
if (HERE/'body_proof_check.log').exists():paths.append(HERE/'body_proof_check.log')
out=dict(record=rec,pysat_version=pysat.__version__,hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
(HERE/'body_proof_result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(rec),flush=True)
