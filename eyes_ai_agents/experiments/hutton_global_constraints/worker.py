import hashlib,json,sys,time
from pathlib import Path
import z3

def digest(b):return hashlib.sha256(b).hexdigest()

def build(job):
    n=job['n'];period=job['period'];support=job['support']
    solver=z3.Solver();solver.set(timeout=job['timeout_ms'],max_memory=2048,random_seed=333)
    key=[z3.Int(f'k{i}') for i in range(period)]
    for k in key:solver.add(k>=1,k<=n)
    initial=z3.Array('initial',z3.IntSort(),z3.IntSort())
    for c in range(n):solver.add(z3.Select(initial,c)==c)
    states={(): (initial,initial,z3.IntVal(0))};nodes=[]
    for row in job['prefixes']:
        for t,c in enumerate(row):
            prefix=tuple(row[:t+1])
            if prefix in states:continue
            a,d,f=states[prefix[:-1]];node=len(nodes)
            p,i,j,front,carry=[z3.Int(f'{v}{node}') for v in ['p','i','j','f','w']]
            solver.add(z3.Or([p==v for v in support]))
            solver.add(i==z3.Select(a,c),j==z3.Select(a,p),p==z3.Select(d,j),c==z3.Select(d,i),i>=0,i<n,j>=0,j<n)
            solver.add(carry>=-2,carry<=0,i-j-key[t%period]-f-1==n*carry)
            solver.add(front==z3.If(i==0,p,z3.If(j==0,c,f)),front>=0,front<n)
            next_a=z3.Array(f'A{node}',z3.IntSort(),z3.IntSort())
            solver.add(next_a==z3.Store(z3.Store(a,c,j),p,i))
            next_d=z3.Array(f'D{node}',z3.IntSort(),z3.IntSort())
            solver.add(next_d==z3.Store(z3.Store(d,i,p),j,c))
            states[prefix]=(next_a,next_d,front);nodes.append({'prefix':list(prefix),'id':node})
    if 'fixed_key' in job:
        for k,v in zip(key,job['fixed_key']):solver.add(k==v)
    return solver,key,nodes

def main():
    path=Path(sys.argv[1]);out=Path(sys.argv[2]);job=json.loads(path.read_text())
    started=time.perf_counter();solver,key,nodes=build(job);built=time.perf_counter()
    smt=solver.to_smt2().encode();formula=out.with_suffix('.smt2');formula.write_bytes(smt)
    print('built',len(nodes),'nodes',len(smt),'bytes',built-started,'seconds',flush=True)
    before=time.perf_counter();answer=solver.check();after=time.perf_counter()
    # Freeze key before downstream source or suffix evaluation.
    report={'status':str(answer),'key':None,'job_sha256':digest(path.read_bytes()),'formula_sha256':digest(smt),
            'worker_sha256':digest(Path(__file__).read_bytes()),'z3_version':z3.get_version_string(),
            'nodes':len(nodes),'formula_bytes':len(smt),'build_seconds':built-started,'solver_seconds':after-before,
            'reason_unknown':solver.reason_unknown() if answer==z3.unknown else None,'statistics':str(solver.statistics())}
    if answer==z3.sat:report['key']=[solver.model().eval(k).as_long() for k in key]
    out.write_text(json.dumps(report,indent=2)+'\n');print(report['status'],report['solver_seconds'],report['key'],flush=True)

if __name__=='__main__':main()
