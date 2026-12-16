from concurrent.futures import ProcessPoolExecutor,as_completed
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import threading
import time
import encoding
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PAIRS={'01':[0,1],'13':[1,3]}


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def worker(task):
    pair,index,maps,last,limit,deadline=task;start=time.monotonic();stop=HERE/f'pair{pair}.stop';prefix=f'pair{pair}_case{index:03}'
    if stop.exists() or time.time()>=deadline:return {'pair':pair,'index':index,'limit':limit,'status':'UNKNOWN_NOT_STARTED','seconds':time.monotonic()-start}
    model=encoding.build(9,maps,last);raw=encoding.dimacs(model);assumptions=[s if j in PAIRS[pair] else -s for j,s in enumerate(model['selectors'])]
    path=HERE/f'{prefix}.cnf.gz'
    if not path.exists():
        with gzip.open(path,'wb') as f:f.write(raw)
    remaining=min(limit,deadline-time.time());out={'pair':pair,'index':index,'last':last,'limit':limit,'cnf_sha256':hashlib.sha256(raw).hexdigest(),
             'variables':model['top'],'clauses':len(model['clauses']),'assumptions':assumptions}
    with Solver(name='g4',bootstrap_with=model['clauses']) as solver:
        done=threading.Event()
        def interrupt():
            end=time.monotonic()+max(.001,remaining)
            while not done.wait(.02):
                if time.monotonic()>=end or stop.exists():solver.interrupt();return
        timer=threading.Thread(target=interrupt,daemon=True);timer.start()
        try:got=solver.solve_limited(assumptions=assumptions,expect_interrupt=True)
        finally:done.set();timer.join()
        out['status']='SAT' if got else 'UNSAT' if got is False else 'UNKNOWN';out['stats']=solver.accum_stats()
        if got:
            path=HERE/f'{prefix}.model.json';path.write_text(json.dumps(solver.get_model())+'\n');out['model_sha256']=sha(path);stop.write_text(str(index)+'\n')
    out['seconds']=time.monotonic()-start;(HERE/f'{prefix}_t{limit}.json').write_text(json.dumps(out,indent=2)+'\n');return out


def main():
    assert not (HERE/'result.json').exists();start=time.monotonic()
    previous=ROOT/'experiments/incremental_triple_words';assert sha(HERE/'encoding.py')==sha(previous/'encoding.py')
    old=json.loads((previous/'result.json').read_text());assert old['complete'];maps=[{int(k):v for k,v in m.items()} for m in old['phases'][0]['maps']]
    native=json.loads((ROOT/'experiments/triple_action_cnf/result.json').read_text());cases=native['phases'][0]['cases']
    knownpath=ROOT/'experiments/triple_action_cnf/supplied.json';known=json.loads(knownpath.read_text());checks=[]
    for j,p in enumerate(known):
        sourcemaps=[{int(k):v for k,v in m.items()} for m in old['phases'][j+1]['maps']];model=encoding.build(9,sourcemaps,p['actions'][-1])
        full=encoding.assignment(model,p['chart'],p['actions']);tests=[]
        for mask in range(16):
            values=full[:]
            for i,s in enumerate(model['selectors']):values[s-1]=s if mask>>i&1 else -s
            signed=set(values);assert all(any(lit in signed for lit in c) for c in model['clauses']);tests.append(hashlib.sha256(json.dumps(values).encode()).hexdigest())
        checks.append({'source':j,'all_selector_assignment_sha256':tests})
    (HERE/'calibration.json').write_text(json.dumps(checks,indent=2)+'\n')
    inherited=[]
    for record in old['phases'][0]['trace']:
        for entry in record['attempts']:
            if entry['context']==1 and entry['status']=='SAT':inherited.append((previous/entry['model_path'],record['last'],entry['model_sha256']))
    assert inherited;path,last,digest=inherited[0];assert sha(path)==digest
    (HERE/'inherited03.json').write_text(json.dumps({'model_path':str(path.relative_to(ROOT)).replace('\\','/'),'model_sha256':digest,'last':last},indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',previous/'result.json',previous/'audit.json',ROOT/'experiments/triple_action_cnf/result.json',knownpath,path,HERE/'PLAN.md',HERE/'encoding.py',HERE/'regenerate.py',HERE/'run.py',HERE/'calibration.json',HERE/'inherited03.json']
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths};trace=[];terminal={};deadline=time.time()+180
    pending=[('01',0)]+[('13',i) for i in range(9)]
    for limit in (2,8,32,128):
        if not pending or time.time()>=deadline:break
        with ProcessPoolExecutor(max_workers=16) as pool:
            futures=[pool.submit(worker,(pair,index,maps,cases[index],limit,deadline)) for pair,index in pending]
            for future in as_completed(futures):
                r=future.result();trace.append(r)
                if r['status'] in ('SAT','UNSAT'):terminal[f"{r['pair']}_{r['index']}"]=r
                print('pair',r['pair'],'case',r['index'],'t',limit,r['status'],round(r['seconds'],3),flush=True)
        sat={r['pair'] for r in terminal.values() if r['status']=='SAT'}
        pending=[(pair,index) for pair,index in pending if pair not in sat and f'{pair}_{index}' not in terminal]
    assert all(sha(ROOT/p)==h for p,h in hashes.items())
    groups={pair:'SAT_GEOMETRY' if any(r['pair']==pair and r['status']=='SAT' for r in terminal.values()) else 'UNKNOWN_NOT_CERTIFIED' for pair in PAIRS}
    out={'complete':True,'maps':maps,'cases':cases,'groups':groups,'trace':trace,'terminal':terminal,'budget':180,'max_workers':16,'seconds':time.monotonic()-start,'hashes':hashes}
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n');print(groups,flush=True)


if __name__=='__main__':main()
