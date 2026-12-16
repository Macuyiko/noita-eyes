import hashlib,json,sys,time
from pathlib import Path
import z3
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(job):
    n=job['n'];width=(n-1).bit_length();solver=z3.Solver();solver.set(timeout=job['timeout_ms'],max_memory=2048,random_seed=340)
    q=[z3.BitVec(f'q{i}',width) for i in range(n)];mask=z3.BitVec('support_mask',n)
    for v in q:solver.add(z3.ULT(v,n))
    solver.add(z3.Distinct(q),q[0]==0,q[1]==1,z3.Extract(0,0,mask)==0)
    solver.add(z3.PbLe([(z3.Extract(i,i,mask)==1,1) for i in range(1,n)],job['cap']))
    for a,b in job['edges']:
        temp=z3.ZeroExt(1,q[b])+n-z3.ZeroExt(1,q[a]);d=z3.If(z3.UGE(temp,n),temp-n,temp)
        shift=z3.ZeroExt(n-(width+1),d)
        solver.add(z3.Extract(0,0,z3.LShR(mask,shift))==1)
    if 'fixed_q' in job:
        for v,x in zip(q,job['fixed_q']):solver.add(v==x)
    return solver,q,mask
def main():
    path=Path(sys.argv[1]);out=Path(sys.argv[2]);job=json.loads(path.read_text());start=time.perf_counter();solver,q,mask=build(job);built=time.perf_counter()
    smt=solver.to_smt2().encode();out.with_suffix('.smt2').write_bytes(smt);print('built',len(job['edges']),'edges',len(smt),'bytes',flush=True)
    t=time.perf_counter();answer=solver.check();ended=time.perf_counter()
    result={'status':str(answer),'q':None,'support':None,'job_sha256':sha(path),'worker_sha256':sha(Path(__file__)),
       'formula_sha256':hashlib.sha256(smt).hexdigest(),'formula_bytes':len(smt),'build_seconds':built-start,'solver_seconds':ended-t,
       'reason_unknown':solver.reason_unknown() if answer==z3.unknown else None,'version':z3.get_version_string(),'statistics':str(solver.statistics())}
    if answer==z3.sat:
        model=solver.model();result['q']=[model.eval(v).as_long() for v in q];bits=model.eval(mask).as_long();result['support']=[i for i in range(job['n']) if bits>>i&1]
    out.write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['solver_seconds'],flush=True)
if __name__=='__main__':main()
