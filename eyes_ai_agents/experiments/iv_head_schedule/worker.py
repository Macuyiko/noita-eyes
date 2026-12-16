import hashlib,json,platform,sys,time
from pathlib import Path
import pysat,pysat.solvers,pysolvers
from pysat.solvers import Minicard
from encoding import Layout,constraints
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
    assert job['mode'] in ('cipher','oracle') and set(job)==({'mode','name','n','cap','rows'}|({'head'} if job['mode']=='oracle' else set()));n=job['n'];rows=job['rows'];L=Layout(n,max(map(len,rows))-2,job['cap']);obs=observations(rows,n);h=hashlib.sha256();count=cards=0
    with Minicard() as solver:
        for frame in constraints(L,obs):
            if frame[0]=='clause':solver.add_clause(frame[1]);count+=1
            else:solver.add_atmost(frame[1],frame[2]);cards+=1
            h.update(pack(frame)+b'\n')
        meta={'name':job['name'],'variables':L.variables,'clauses':count,'atmost_constraints':cards,'formula_sha256':h.hexdigest(),'observations_sha256':hashlib.sha256(pack(obs)).hexdigest()};event('FORMULA_DONE',**meta);event('SOLVE_ENTER',name=job['name']);active={job['head']} if job['mode']=='oracle' else set(range(n));roundno=0;queries=[];sat=False;selected_head=None
        while active and not sat:
            roundno+=1
            for head in range(n):
                if head not in active:continue
                before=solver.accum_stats();started=time.monotonic();solver.conf_budget(256);event('QUERY_START',name=job['name'],round=roundno,head=head,assumption=L.Z(head),requested_quantum=256,before=before);answer=solver.solve_limited(assumptions=[L.Z(head)]);after=solver.accum_stats();query={'round':roundno,'head':head,'assumption':L.Z(head),'requested_quantum':256,'result':answer,'before':before,'after':after,'elapsed':time.monotonic()-started};queries.append(query);event('QUERY_END',name=job['name'],**query)
                if answer is True:sat=True;selected_head=head;break
                if answer is False:active.remove(head)
        stats=solver.accum_stats();out={**meta,'status':'SAT' if sat else 'UNSAT_UNVERIFIED','stats':stats,'queries':queries,'selected_head':selected_head}
        if sat:
            model=solver.get_model();positive={x for x in model if x>0};u=[u for u in range(n) if L.Z(u) in positive];assert len(u)==1;G=[]
            for x in range(n):
                yy=[y for y in range(n) if L.P(x,y) in positive];assert len(yy)==1;G.append(yy[0])
            assert u[0]==selected_head;A=[x for x in range(n) if L.M(0,x) in positive];out.update(u=u[0],G=G,A=A,model_sha256=hashlib.sha256(pack(model)).hexdigest())
    return out

def main():
    jobpath=Path(sys.argv[1]);result=Path(sys.argv[2]);job=json.loads(jobpath.read_text());assert pysat.__version__=='1.9.dev17';event('WORKER_ENTER',mode=job['mode'],job_sha256=sha(jobpath),python=platform.python_version(),pysat=pysat.__version__,runtime={str(Path(p)):sha(p) for p in (sys.executable,sys._base_executable,pysat.solvers.__file__,pysolvers.__file__)})
    if job['mode']=='spin':
        while True:pass
    elif job['mode'] in ('php','limited'):
        with Minicard() as solver:
            for pigeon in range(30):solver.add_clause([1+pigeon*29+h for h in range(29)])
            for h in range(29):solver.add_atmost([1+pigeon*29+h for pigeon in range(30)],1)
            event('SOLVE_ENTER',name=job['mode'])
            if job['mode']=='php':sat=solver.solve();out={'status':'SAT' if sat else 'UNSAT_UNVERIFIED','stats':solver.accum_stats()}
            else:
                probes=[{'requested_quantum':0,'native_called':False,'result':None}]
                for quantum in (1,7):
                    before=solver.accum_stats();solver.conf_budget(quantum);answer=solver.solve_limited();after=solver.accum_stats();probe={'requested_quantum':quantum,'native_called':True,'result':answer,'before':before,'after':after};probes.append(probe);event('LIMITED_PROBE',**probe)
                out={'status':'LIMITED_COMPLETE','probes':probes}
    elif job['mode']=='batch':
        booleans=[]
        for C in job['booleans']:
            with Minicard(bootstrap_with=C) as solver:
                sat=solver.solve();positive={v for v in (solver.get_model() or []) if v>0};booleans.append({'sat':sat,'assignment':[x in positive for x in range(1,7)] if sat else None})
        event('BOOLEAN_BATCH_DONE',count=len(booleans));cards=[]
        for fixture in job['cards']:
            with Minicard() as solver:
                for j,b in enumerate(fixture['bits']):solver.add_clause([j+1 if b else -(j+1)])
                solver.add_atmost(fixture['lits'],fixture['bound']);cards.append(solver.solve())
        event('CARD_BATCH_DONE',count=len(cards));tiny=[solve_cipher(c) for c in job['tiny']];out={'status':'BATCH_COMPLETE','booleans':booleans,'cards':cards,'tiny':tiny}
    else:out=solve_cipher(job)
    result.write_text(json.dumps(out,indent=2)+'\n');event('END',result_sha256=sha(result))
if __name__=='__main__':main()
