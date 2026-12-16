import hashlib,json,platform,sys,time
from pathlib import Path
import pysat,pysat.solvers,pysolvers
from pysat.solvers import Minicard
from model import frames,metadata
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def event(event_name,**kw):print(json.dumps(dict(event=event_name,time=time.monotonic(),**kw)),flush=True)

def cipher(job):
    assert set(job)=={'mode','m','lengths','cap','events'}
    with Minicard() as solver:
        for f in frames(job['m'],job['lengths'],job['cap'],job['events']):
            if f[0]=='clause':solver.add_clause(f[1])
            else:solver.add_atmost(f[1],f[2])
        meta=metadata(job);event('FORMULA_DONE',**meta);event('SOLVE_ENTER');sat=solver.solve();event('SOLVE_RETURN',sat=sat)
        out=dict(status='SAT' if sat else 'UNSAT_UNVERIFIED',**meta,stats=solver.accum_stats())
        if sat:
            m=job['m'];positive={x for x in solver.get_model() if x>0}
            out['q']=[next(p for p in range(m) if 1+x*m+p in positive) for x in range(m)]
            out['S']=[p for p in range(m) if 1+m*m+p in positive]
            out['positive_primary']=[v for v in sorted(positive) if v<=m*m+m]
            out['positive_auxiliary']=[v for v in sorted(positive) if m*m+m<v<=meta['variables']]
        return out

def main():
    jobpath,outpath=map(Path,sys.argv[1:]);job=json.loads(jobpath.read_text());assert pysat.__version__=='1.9.dev17'
    event('WORKER_ENTER',job_sha256=sha(jobpath),python=platform.python_version(),pysat=pysat.__version__,
          runtime={str(Path(p)):sha(p) for p in [sys.executable,sys._base_executable,pysat.solvers.__file__,pysolvers.__file__]})
    if job['mode']=='spin':
        while True:pass
    elif job['mode']=='php':
        with Minicard() as solver:
            for p in range(30):solver.add_clause([1+29*p+h for h in range(29)])
            for h in range(29):solver.add_atmost([1+29*p+h for p in range(30)],1)
            event('SOLVE_ENTER');sat=solver.solve();out=dict(status='SAT' if sat else 'UNSAT_UNVERIFIED')
    elif job['mode']=='batch':
        booleans=[];cards=[]
        for C in job['booleans']:
            with Minicard(bootstrap_with=C) as solver:booleans.append(solver.solve())
        for f in job['cards']:
            with Minicard() as solver:
                for j,b in enumerate(f['bits']):solver.add_clause([j+1 if b else -(j+1)])
                solver.add_atmost(f['lits'],f['bound']);cards.append(solver.solve())
        out=dict(status='BATCH_COMPLETE',booleans=booleans,cards=cards,tiny=[cipher(j) for j in job['tiny']])
    else:out=cipher(job)
    outpath.write_text(json.dumps(out,indent=2)+'\n');event('END',result_sha256=sha(outpath))
if __name__=='__main__':main()
