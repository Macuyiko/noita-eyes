import hashlib,json,platform,sys,time
from pathlib import Path
import pysat,pysat.solvers,pysolvers
from pysat.solvers import Minisat22
from encoding import Layout,clauses
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def event(event_name,**kw):print(json.dumps({'event':event_name,'time':time.monotonic(),**kw}),flush=True)

def observations(rows,n):
    out=[]
    for u in range(n):
        for raw in rows:
            own={x:x for x in range(n) if x!=u};top=u
            for j,c in enumerate(raw):
                if j==0:
                    if c!=u:own[u]=own.pop(c)
                else:
                    assert c!=top;x=own.pop(c);out.append((u,j-1,x));own[top]=x
                top=c
    return out

def solve_cipher(job):
    assert set(job)=={'mode','name','n','cap','rows'} and job['mode']=='cipher';n=job['n'];rows=job['rows'];L=Layout(n,max(map(len,rows))-2,job['cap']);obs=observations(rows,n);h=hashlib.sha256();count=0
    with Minisat22() as solver:
        for clause in clauses(L,obs):solver.add_clause(clause);h.update(pack(clause)+b'\n');count+=1
        meta={'name':job['name'],'variables':L.variables,'clauses':count,'cnf_sha256':h.hexdigest(),'observations_sha256':hashlib.sha256(pack(obs)).hexdigest()};event('CNF_DONE',**meta);event('SOLVE_ENTER',name=job['name']);sat=solver.solve();stats=solver.accum_stats();out={**meta,'status':'SAT' if sat else 'UNSAT_UNVERIFIED','stats':stats}
        if sat:
            model=solver.get_model();positive={x for x in model if x>0};u=[u for u in range(n) if L.Z(u) in positive];assert len(u)==1;G=[]
            for x in range(n):
                yy=[y for y in range(n) if L.P(x,y) in positive];assert len(yy)==1;G.append(yy[0])
            A=[x for x in range(n) if L.M(0,x) in positive];out.update(u=u[0],G=G,A=A,model_sha256=hashlib.sha256(pack(model)).hexdigest())
    return out

def main():
    jobpath=Path(sys.argv[1]);result=Path(sys.argv[2]);job=json.loads(jobpath.read_text());assert pysat.__version__=='1.9.dev17';event('WORKER_ENTER',mode=job['mode'],job_sha256=sha(jobpath),python=platform.python_version(),pysat=pysat.__version__,runtime={str(Path(p)):sha(p) for p in (sys.executable,sys._base_executable,pysat.solvers.__file__,pysolvers.__file__)})
    if job['mode']=='spin':
        while True:pass
    elif job['mode']=='php':
        with Minisat22() as solver:
            for pigeon in range(20):solver.add_clause([1+pigeon*19+h for h in range(19)])
            for h in range(19):
                for a in range(20):
                    for b in range(a+1,20):solver.add_clause([-(1+a*19+h),-(1+b*19+h)])
            event('SOLVE_ENTER',name='php');sat=solver.solve();out={'status':'SAT' if sat else 'UNSAT_UNVERIFIED','stats':solver.accum_stats()}
    elif job['mode']=='batch':
        booleans=[]
        for C in job['booleans']:
            with Minisat22(bootstrap_with=C) as solver:
                sat=solver.solve();positive={v for v in (solver.get_model() or []) if v>0};booleans.append({'sat':sat,'assignment':[x in positive for x in range(1,7)] if sat else None})
        event('BOOLEAN_BATCH_DONE',count=len(booleans));tiny=[solve_cipher(c) for c in job['tiny']];out={'status':'BATCH_COMPLETE','booleans':booleans,'tiny':tiny}
    else:out=solve_cipher(job)
    result.write_text(json.dumps(out,indent=2)+'\n');event('END',result_sha256=sha(result))
if __name__=='__main__':main()
