import hashlib,json,sys,time
from pathlib import Path
import z3
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(job):
    n=job['n'];heads=job['letter_heads'];width=(n-1).bit_length()
    solver=z3.SolverFor('QF_BV');solver.set(timeout=job['timeout_ms'],max_memory=2048,random_seed=336)
    q=[z3.BitVec(f'q{i}',width) for i in range(n)]
    solver.add(z3.Distinct(q))
    for v in q:solver.add(z3.ULT(v,n))
    if 'fixed_positions' in job:
        for v,x in zip(q,job['fixed_positions']):solver.add(v==x)
    kinds={};cache={};nodes=[]
    def position(prefix,card):
        if not prefix:return q[card]
        key=(prefix,card)
        if key not in cache:
            p=position(prefix[:-1],card)
            space=z3.If(p==n-2,n-1,z3.If(p==n-1,n-2,p))
            letter=z3.If(p==0,n-1,p-1)
            cache[key]=z3.If(kinds[prefix],space,letter)
        return cache[key]
    for row in job['prefixes']:
        for t,c in enumerate(row):
            prefix=tuple(row[:t+1])
            if prefix in kinds:continue
            p=position(prefix[:-1],c);kinds[prefix]=p==n-1
            solver.add(z3.Or([p==h for h in heads+[n-1]]));nodes.append(prefix)
    return solver,q,{'nodes':len(nodes),'cached_positions':len(cache)}
def main():
    path=Path(sys.argv[1]);out=Path(sys.argv[2]);job=json.loads(path.read_text());start=time.perf_counter()
    solver,q,stats=build(job);built=time.perf_counter();formula=solver.to_smt2().encode();out.with_suffix('.smt2').write_bytes(formula)
    print('built',stats,len(formula),'bytes',built-start,'seconds',flush=True)
    before=time.perf_counter();answer=solver.check();after=time.perf_counter()
    r={'status':str(answer),'positions':None,'job_sha256':sha(path),'worker_sha256':sha(Path(__file__)),'formula_sha256':hashlib.sha256(formula).hexdigest(),
       'formula_bytes':len(formula),'build_seconds':built-start,'solver_seconds':after-before,'z3_version':z3.get_version_string(),'stats':stats,
       'reason_unknown':solver.reason_unknown() if answer==z3.unknown else None,'native_statistics':str(solver.statistics())}
    if answer==z3.sat:r['positions']=[solver.model().eval(v).as_long() for v in q]
    out.write_text(json.dumps(r,indent=2)+'\n');print(str(answer),r['solver_seconds'],flush=True)
if __name__=='__main__':main()
