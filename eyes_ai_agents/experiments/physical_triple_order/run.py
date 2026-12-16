from concurrent.futures import ProcessPoolExecutor,as_completed
import gzip
import hashlib
import json
from pathlib import Path
import threading
import time
import base
import model
import physical
import pysat
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def worker(task):
    name,index,rows,last,limit,deadline=task;started=time.monotonic();stop=HERE/f'{name}.stop';prefix=f'{name}_{index:03}'
    if stop.exists() or time.time()>=deadline:return {'index':index,'limit':limit,'status':'UNKNOWN_NOT_STARTED','seconds':time.monotonic()-started}
    built=model.build(rows,last);raw=base.dimacs(built);construction=time.monotonic()-started
    out={'index':index,'last':last,'limit':limit,'variables':built['top'],'clauses':len(built['clauses']),
         'cnf_sha256':hashlib.sha256(raw).hexdigest(),'construction_seconds':construction,'solver_version':pysat.__version__}
    if stop.exists() or time.time()>=deadline:return dict(out,status='UNKNOWN_CONSTRUCTION_BUDGET',seconds=time.monotonic()-started)
    native_start=time.monotonic()
    with Solver(name='g4',bootstrap_with=built['clauses']) as solver:
        out['bootstrap_seconds']=time.monotonic()-native_start
        remaining=min(limit,deadline-time.time())
        if remaining<=.01 or stop.exists():return dict(out,status='UNKNOWN_BOOTSTRAP_BUDGET',seconds=time.monotonic()-started)
        done=threading.Event()
        def interrupt():
            end=time.monotonic()+remaining
            while not done.wait(.02):
                if time.monotonic()>=end or stop.exists():solver.interrupt();return
        timer=threading.Thread(target=interrupt,daemon=True);timer.start();search_start=time.monotonic()
        try:got=solver.solve_limited(expect_interrupt=True)
        finally:done.set();timer.join()
        out['search_seconds']=time.monotonic()-search_start;out['stats']=solver.accum_stats()
        out['status']='SAT' if got else 'UNSAT' if got is False else 'UNKNOWN'
        if got:
            values=solver.get_model();path=HERE/f'{prefix}.model.json';path.write_text(json.dumps(values)+'\n');out['model_sha256']=sha(path)
            chart,actions,head=model.decode(built,values);decoded,error=physical.replay(chart,rows,head,built['windows'])
            if error:
                out.update(status='INVALID_NATIVE_WITNESS',replay_error=error);stop.write_text('INVALID\n')
            else:
                normalized,key=physical.normalize(chart,head);norm,err=physical.replay(normalized,rows,list(range(9)),built['windows']);assert err is None and norm['words']==decoded['words']
                inputs={panel:[physical.allowed(9).index(p) for p in word] for panel,word in decoded['words'].items()}
                key_data={'key':key,'chart':chart,'initial_head':head,'normalized_chart':normalized,'actions':actions,'inputs':inputs,
                          'retained_words':[0,2,3],'full_cells':sum(map(len,rows.values()))}
                keypath=HERE/f'{prefix}.key.json';keypath.write_text(json.dumps(key_data,indent=2)+'\n');out['key_sha256']=sha(keypath)
                with gzip.open(HERE/f'{prefix}.cnf.gz','wb') as f:f.write(raw)
                stop.write_text('SAT\n')
    out['seconds']=time.monotonic()-started;(HERE/f'{prefix}_t{limit}.json').write_text(json.dumps(out,indent=2)+'\n');return out


def phase(name,rows,cases):
    started=time.monotonic();deadline=time.time()+180;trace=[];terminal={};pending=list(range(len(cases)));status='UNKNOWN_BUDGET'
    assert not (HERE/f'{name}.stop').exists()
    for limit in (2,8,32,128):
        if not pending or time.time()>=deadline or (HERE/f'{name}.stop').exists():break
        with ProcessPoolExecutor(max_workers=16) as pool:
            jobs=[pool.submit(worker,(name,i,rows,cases[i],limit,deadline)) for i in pending]
            for future in as_completed(jobs):
                r=future.result();trace.append(r)
                if r['status'] in ('SAT','UNSAT'):terminal[str(r['index'])]=r
                if r['status'] in ('SAT','INVALID_NATIVE_WITNESS'):status=r['status']
                if r['status'] in ('SAT','UNSAT','INVALID_NATIVE_WITNESS'):print(name,'case',r['index'],'t',limit,r['status'],round(r['seconds'],3),flush=True)
        pending=[i for i in pending if str(i) not in terminal]
        if status in ('SAT','INVALID_NATIVE_WITNESS'):break
        if not pending:status='ALL_CASES_UNSAT_UNCERTIFIED';break
    out={'name':name,'status':status,'cases':cases,'trace':trace,'terminal':terminal,'unresolved_cases':pending,
         'seconds':time.monotonic()-started,'budget':180,'max_workers':16}
    (HERE/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n');return out


def main():
    assert not (HERE/'result.json').exists(),'frozen result exists'
    started=time.monotonic();pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS'
    for p,h in pre['hashes'].items():assert sha(ROOT/p)==h
    corpuspath=ROOT/'data/corpus.json';corpus=json.loads(corpuspath.read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sourcepath=ROOT/'experiments/moving_triple_blank/sources.json';sources=json.loads(sourcepath.read_text())
    oldpath=ROOT/'experiments/triple_action_cnf/result.json';old=json.loads(oldpath.read_text())
    paths=[corpuspath,sourcepath,oldpath,HERE/'PLAN.md',HERE/'base.py',HERE/'logic.py',HERE/'model.py',HERE/'physical.py',HERE/'preflight.py',HERE/'preflight.json',HERE/'tiny.json',HERE/'logic_preflight.json',Path(__file__)]
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths};phases=[]
    for j,(name,rows) in enumerate([('actual',corpus)]+[(f'source_{i}',s['panels']) for i,s in enumerate(sources)]):
        phases.append(phase(name,rows,old['phases'][j]['cases']));assert all(sha(ROOT/p)==h for p,h in hashes.items())
        invalid=phases[-1]['status']=='INVALID_NATIVE_WITNESS'
        out={'complete':len(phases)==3,'invalid':invalid,'phases':phases,'hashes':hashes,'seconds':time.monotonic()-started}
        (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
        if invalid:return


if __name__=='__main__':main()
