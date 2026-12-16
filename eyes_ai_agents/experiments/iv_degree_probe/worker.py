import hashlib,json,platform,sys,time
from pathlib import Path
import pysat,pysat.solvers,pysolvers
from pysat.solvers import Minicard
from model import base,matching
from edges import links
from degree import frames,edge_id
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def event(event_name,**kw):print(json.dumps(dict(event=event_name,time=time.monotonic(),**kw)),flush=True)

def cipher(job):
    assert set(job)=={'mode','name','n','cap','rows'};n=job['n'];T=max(map(len,job['rows']))-1;cap=job['cap'];last=n*T+n;cache={};h=hashlib.sha256();clauses=cards=0
    with Minicard() as solver:
        for frame in base(n,T,cap,job['rows']):
            if frame[0]=='clause':solver.add_clause(frame[1]);clauses+=1
            else:solver.add_atmost(frame[1],frame[2]);cards+=1
            h.update(pack(frame)+b'\n')
        meta=dict(name=job['name'],base_variables=last,base_clauses=clauses,base_cards=cards,base_sha256=h.hexdigest());event('FORMULA_DONE',**meta)
        dh=hashlib.sha256();degree_count=0
        for clause in frames(n,T):solver.add_clause(clause);dh.update(pack(clause)+b'\n');degree_count+=1
        cache={(x,y):edge_id(x,y,n,T) for x in range(n) for y in range(n)};last=n*T+n+n*n;meta.update(degree_variables=n*n,degree_clauses=degree_count,degree_sha256=dh.hexdigest());event('DEGREE_DONE',**meta);cuts=0
        for query in range(50001):
            if query==50000:return dict(status='UNKNOWN_QUERYCAP',**meta,queries=query,cuts=cuts,variables=last,stats=solver.accum_stats())
            event('QUERY_ENTER',name=job['name'],query=query,assumptions=[]);sat=solver.solve();assert isinstance(sat,bool);event('QUERY_RETURN',name=job['name'],query=query,sat=sat)
            if not sat:return dict(status='UNSAT_UNVERIFIED',**meta,queries=query+1,cuts=cuts,variables=last,stats=solver.accum_stats())
            positive={v for v in solver.get_model() if v>0};heads=[u for u in range(n) if 1+T*n+u in positive];assert len(heads)==1;u=heads[0];rows=[sum(int(1+t*n+x in positive)<<x for x in range(n)) for t in range(T)];assert all(row.bit_count()==cap and not(row>>u&1) for row in rows);event('CANDIDATE',query=query,iteration=cuts,u=u,rows=rows);answer=matching(rows,u,n)
            if answer['status']=='MATCHED':return dict(status='SAT',**meta,queries=query+1,cuts=cuts,variables=last,u=u,G=answer['G'],A=[x for x in range(n) if rows[0]>>x&1],membership=rows,stats=solver.accum_stats())
            assert len(answer['S'])>=2 and len(answer['N'])>=1;new=[];ids=[];link_hash=hashlib.sha256();link_count=0
            for x in answer['S']:
                for y in range(n):
                    if y==u or y in answer['N']:continue
                    if (x,y) not in cache:
                        last+=1;cache[x,y]=last;new.append([x,y,last])
                        for link in links(last,x,y,n,T):solver.add_clause(link);link_hash.update(pack(link)+b'\n');link_count+=1
                    ids.append(cache[x,y])
            clause=[-(1+T*n+u)]+sorted(set(ids));solver.add_clause(clause);event('HALL_CUT',query=query,iteration=cuts,u=u,S=answer['S'],N=answer['N'],signature=answer['signature'],new_edges=new,link_clauses=link_count,link_sha256=link_hash.hexdigest(),clause=clause);cuts+=1

def main():
    jobpath=Path(sys.argv[1]);outpath=Path(sys.argv[2]);job=json.loads(jobpath.read_text());assert pysat.__version__=='1.9.dev17';event('WORKER_ENTER',mode=job['mode'],job_sha256=sha(jobpath),python=platform.python_version(),pysat=pysat.__version__,runtime={str(Path(p)):sha(p) for p in (sys.executable,sys._base_executable,pysat.solvers.__file__,pysolvers.__file__)})
    if job['mode']=='spin':
        while True:pass
    elif job['mode']=='php':
        with Minicard() as solver:
            for p in range(30):solver.add_clause([1+29*p+h for h in range(29)])
            for h in range(29):solver.add_atmost([1+29*p+h for p in range(30)],1)
            solver.add_clause([871]);event('SOLVE_ENTER',name='php',assumptions=[871]);sat=solver.solve(assumptions=[871]);out=dict(status='SAT' if sat else 'UNSAT_UNVERIFIED')
    elif job['mode']=='batch':
        booleans=[];cards=[]
        for C in job['booleans']:
            with Minicard(bootstrap_with=C) as solver:booleans.append(solver.solve())
        for f in job['cards']:
            with Minicard() as solver:
                for j,b in enumerate(f['bits']):solver.add_clause([j+1 if b else -(j+1)])
                solver.add_atmost(f['lits'],f['bound']);cards.append(solver.solve())
        tiny=[cipher(c) for c in job['tiny']];out=dict(status='BATCH_COMPLETE',booleans=booleans,cards=cards,tiny=tiny)
    else:out=cipher(job)
    outpath.write_text(json.dumps(out,indent=2)+'\n');event('END',result_sha256=sha(outpath))
if __name__=='__main__':main()
