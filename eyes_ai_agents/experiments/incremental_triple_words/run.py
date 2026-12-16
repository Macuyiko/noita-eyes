from concurrent.futures import ProcessPoolExecutor,as_completed
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import threading
import time
import encoding
import pysat
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def transport(rows):
    edges={}
    for name,row in rows.items():
        positions=list(range(1,84));blank=0;path=[]
        for c in row:
            target=positions[c];path.append((blank,target));positions[c],blank=blank,target
        edges[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(edges[a][s+k],edges[b][t+k])]
        m=dict(pairs);assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m);maps.append(m)
    return maps


def induced(chart,p,n):
    return {x:chart.index(sum(1<<p[c] for c in range(n) if mask>>c&1)) for x,mask in enumerate(chart)}


def tiny():
    oldpath=ROOT/'experiments/triple_action_cnf/tiny.json';old=json.loads(oldpath.read_text());results=[]
    for j,c in enumerate(old):
        n=c['n'];maps=[{int(k):v for k,v in m.items()} for m in c['maps']];fixed=c.get('chart')
        masks=[sum(1<<x for x in t) for t in itertools.combinations(range(n),3)]
        verdicts=[];model=encoding.build(n,maps,c['last'],fixed)
        with Solver(name='g4',bootstrap_with=model['clauses']) as solver:
            for context in (-1,0,1,-1):
                possible=False
                charts=[fixed] if fixed else ([7]+list(tail) for tail in itertools.permutations(masks[1:]))
                for chart in charts:
                    lastmap=induced(chart,c['last'],n)
                    if context!=1 and any(lastmap[x]!=y for x,y in maps[1].items()):continue
                    if context==0 or any(all(induced(chart,p,n)[x]==y for x,y in maps[0].items()) for p in itertools.permutations(range(n))):possible=True;break
                assumptions=[s if i!=context else -s for i,s in enumerate(model['selectors'])]
                got=solver.solve(assumptions=assumptions);assert got==possible
                if context==-1:assert got==c['expected']
                verdicts.append({'context':context,'expected':possible,'status':got})
            assert solver.solve(assumptions=[-s for s in model['selectors']])
        results.append({'fixture':j,'verdicts':verdicts})
    return results


def worker(task):
    name,index,maps,last,limit,deadline=task;started=time.monotonic();prefix=f'{name}_case{index:03}'
    donepath=HERE/f'{name}_DONE.stop';allpath=HERE/f'{name}_ALL.stop'
    if time.time()>=deadline or donepath.exists() or allpath.exists():return {'index':index,'limit':limit,'attempts':[],'seconds':time.monotonic()-started}
    model=encoding.build(9,maps,last);raw=encoding.dimacs(model);path=HERE/f'{prefix}.cnf.gz'
    if not path.exists():
        with gzip.open(path,'wb') as f:f.write(raw)
    result={'index':index,'last':last,'limit':limit,'cnf_sha256':hashlib.sha256(raw).hexdigest(),'variables':model['top'],
            'clauses':len(model['clauses']),'selectors':model['selectors'],'attempts':[]}
    with Solver(name='g4',bootstrap_with=model['clauses']) as solver:
        for context in (-1,0,1,2,3):
            stop=HERE/f'{name}_ctx{context}.stop'
            if time.time()>=deadline or donepath.exists() or allpath.exists():break
            if stop.exists():continue
            solver.clear_interrupt();remaining=min(limit,deadline-time.time());finished=threading.Event();begin=time.monotonic()
            def interrupt():
                end=time.monotonic()+remaining
                while not finished.wait(.02):
                    if time.monotonic()>=end or stop.exists() or allpath.exists() or donepath.exists():solver.interrupt();return
            thread=threading.Thread(target=interrupt,daemon=True);thread.start()
            assumptions=[s if i!=context else -s for i,s in enumerate(model['selectors'])];before=solver.accum_stats()
            try:got=solver.solve_limited(assumptions=assumptions,expect_interrupt=True)
            finally:finished.set();thread.join()
            entry={'context':context,'assumptions':assumptions,'status':'SAT' if got else 'UNSAT' if got is False else 'UNKNOWN',
                   'seconds':time.monotonic()-begin,'stats_before':before,'stats_after':solver.accum_stats()}
            if got:
                modelpath=HERE/f'{prefix}_t{limit}_ctx{context}.model.json';modelpath.write_text(json.dumps(solver.get_model())+'\n')
                entry['model_path']=modelpath.name;entry['model_sha256']=sha(modelpath)
                if context==-1:allpath.write_text(str(index)+'\n')
                else:
                    stop.write_text(str(index)+'\n')
                    if all((HERE/f'{name}_ctx{c}.stop').exists() for c in range(4)):donepath.write_text('ALL_SUBSETS_SAT\n')
            elif got is False:entry['assumption_core']=solver.get_core()
            result['attempts'].append(entry)
    result['seconds']=time.monotonic()-started;(HERE/f'{prefix}_t{limit}.json').write_text(json.dumps(result,indent=2)+'\n');return result


def phase(name,maps,cases):
    started=time.monotonic();deadline=time.time()+180;trace=[];terminal={};pending=list(range(len(cases)))
    assert not (HERE/f'{name}_DONE.stop').exists() and not (HERE/f'{name}_ALL.stop').exists()
    for limit in (2,8,32,128):
        if time.time()>=deadline or (HERE/f'{name}_DONE.stop').exists() or (HERE/f'{name}_ALL.stop').exists():break
        with ProcessPoolExecutor(max_workers=16) as pool:
            jobs=[pool.submit(worker,(name,i,maps,cases[i],limit,deadline)) for i in pending]
            for future in as_completed(jobs):
                r=future.result();trace.append(r)
                for a in r['attempts']:
                    if a['status'] in ('SAT','UNSAT'):terminal[f"{r['index']}_{a['context']}"]={'case':r['index'],'context':a['context'],'status':a['status']}
                noteworthy=[(a['context'],a['status']) for a in r['attempts'] if a['status']!='UNKNOWN']
                if noteworthy:print(name,'case',r['index'],'t',limit,noteworthy,flush=True)
        # Keep all cases eligible: a fresh round reuses learning across its own
        # contexts; no claim of retained native state between rounds.
    groups={}
    fullsat=any(t['context']==-1 and t['status']=='SAT' for t in terminal.values())
    for context in range(4):
        states=[t for t in terminal.values() if t['context']==context]
        if fullsat or any(t['status']=='SAT' for t in states):groups[str(context)]='SAT_GEOMETRY'
        elif context==3 and any(t['status']=='UNSAT' for t in states):groups[str(context)]='NATIVE_UNSAT_UNCERTIFIED'
        elif len(states)==len(cases) and all(t['status']=='UNSAT' for t in states):groups[str(context)]='NATIVE_UNSAT_UNCERTIFIED'
        else:groups[str(context)]='UNKNOWN_BUDGET'
    out={'name':name,'maps':maps,'cases':cases,'groups':groups,'trace':trace,'terminal':terminal,'seconds':time.monotonic()-started,'budget':180,'max_workers':16}
    (HERE/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n');return out


def main():
    assert not (HERE/'result.json').exists()
    started=time.monotonic();small=tiny();(HERE/'calibration.json').write_text(json.dumps(small,indent=2)+'\n')
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sourcepath=ROOT/'experiments/moving_triple_blank/sources.json';sources=json.loads(sourcepath.read_text())
    oldpath=ROOT/'experiments/triple_action_cnf/result.json';old=json.loads(oldpath.read_text())
    knownpath=ROOT/'experiments/triple_action_cnf/supplied.json';known=json.loads(knownpath.read_text());positive=[]
    for j,s in enumerate(sources):
        maps=transport(s['panels']);p=known[j];model=encoding.build(9,maps,p['actions'][-1]);checks=[]
        for context in (-1,0,1,2,3):
            value=encoding.assignment(model,p['chart'],p['actions'],context);signed=set(value)
            assert all(any(lit in signed for lit in c) for c in model['clauses'])
            checks.append({'context':context,'assignment_sha256':hashlib.sha256(json.dumps(value).encode()).hexdigest()})
        positive.append({'source':j,'cnf_sha256':hashlib.sha256(encoding.dimacs(model)).hexdigest(),'checks':checks})
    (HERE/'supplied.json').write_text(json.dumps(positive,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',sourcepath,oldpath,knownpath,ROOT/'experiments/triple_action_cnf/tiny.json',HERE/'PLAN.md',HERE/'encoding.py',HERE/'run.py',HERE/'calibration.json',HERE/'supplied.json']
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths};phases=[]
    for j,(name,rows) in enumerate([('actual',corpus)]+[(f'source_{i}',s['panels']) for i,s in enumerate(sources)]):
        maps=transport(rows);assert maps==[{int(k):v for k,v in m.items()} for m in old['phases'][j]['maps']]
        phases.append(phase(name,maps,old['phases'][j]['cases']));assert all(sha(ROOT/p)==h for p,h in hashes.items())
        conflict=name=='actual' and any(t['context']==-1 and t['status']=='SAT' for t in phases[-1]['terminal'].values())
        out={'complete':len(phases)==3,'requires_certificate_investigation':conflict,'phases':phases,'hashes':hashes,'seconds':time.monotonic()-started,'pysat':pysat.__version__}
        (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
        if conflict:return


if __name__=='__main__':main()
