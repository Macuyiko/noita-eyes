from concurrent.futures import ProcessPoolExecutor,as_completed
import hashlib
import itertools
import json
from pathlib import Path
import random
import subprocess
import threading
import time
from pysat.solvers import Solver
import encoding

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
CHECK=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
STUTTERS=[[0,1,2,3,4,5,7,8,6],[0,1,2,3,5,6,7,8,4]]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def true(clause,values):return any(values[abs(l)]==(l>0) for l in clause)
def action(p,pair):
    a,b=pair
    return (p[b],p[a]) if encoding.sign(p) else (p[a],p[b])


def replay(maps,chart,ps,signs,last):
    n=len(last);assert len(set(map(tuple,chart.values())))==len(chart)
    assert all(0<=a<n and 0<=b<n and a!=b for a,b in chart.values())
    assert list(map(encoding.sign,ps[:-1]))==list(signs) and ps[-1]==last
    for m,p in zip(maps,ps):
        assert sorted(p)==list(range(n))
        for c,d in m.items():assert action(p,chart[c])==tuple(chart[d])


def worker(task):
    name,n,labels,maps,signs,last,proof_mode,limit,known=task;started=time.monotonic()
    m=encoding.build(n,labels,maps,signs,last);blob=encoding.dimacs(m);(HERE/(name+'.cnf')).write_bytes(blob)
    save(name+'.meta.json',{k:v for k,v in m.items() if k!='clauses'})
    if known is not None:
        values=encoding.values(m,{int(c):p for c,p in known['chart'].items()},known['actions'])
        assert all(true(c,values) for c in m['clauses'])
    out=dict(name=name,n=n,signs=signs,last=last,limit=limit,conflict_cap=900000,proof_mode=proof_mode,
             variables=m['top'],clauses=len(m['clauses']),cnf_sha256=sha(HERE/(name+'.cnf')),meta_sha256=sha(HERE/(name+'.meta.json')),
             construction_seconds=time.monotonic()-started,complete=False)
    boot=time.monotonic()
    with Solver(name='g4',bootstrap_with=m['clauses'],with_proof=proof_mode) as solver:
        out['bootstrap_seconds']=time.monotonic()-boot;solver.conf_budget(900000)
        timer=threading.Timer(limit,solver.interrupt);timer.daemon=True;timer.start();native=time.monotonic()
        try:got=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        out.update(status='SAT' if got is True else 'UNSAT' if got is False else 'UNKNOWN',native_seconds=time.monotonic()-native,stats=solver.accum_stats())
        if got:
            values=solver.get_model();positive=set(v for v in values if v>0)
            assert all(any(l in positive if l>0 else -l not in positive for l in c) for c in m['clauses'])
            chart={c:[next(i for i,v in enumerate(m['left'][c]) if v in positive),next(i for i,v in enumerate(m['right'][c]) if v in positive)] for c in labels}
            ps=[[next(i for i,v in enumerate(row) if v in positive) for row in p] for p in m['matrices']]+[last]
            replay(maps,chart,ps,signs,last);save(name+'.model.json',dict(values=values,chart=chart,actions=ps));out['model_sha256']=sha(HERE/(name+'.model.json'))
        elif got is False and proof_mode:
            proof=solver.get_proof();out['proof_lines']=len(proof)
            (HERE/(name+'.drup')).write_text('\n'.join(proof)+'\n',encoding='ascii');out['proof_sha256']=sha(HERE/(name+'.drup'))
        save(name+'.native.json',out)
    out.update(complete=True,seconds=time.monotonic()-started);save(name+'.json',out);return out


def check_proof(receipt):
    name=receipt['name']
    if receipt['status']!='UNSAT' or not receipt['proof_mode']:return dict(name=name,status='NO_UNSAT_PROOF',verified=False)
    if receipt['proof_lines']>2000000:return dict(name=name,status='UNKNOWN_PROOF_LINE_BUDGET',verified=False)
    assert sha(HERE/(name+'.cnf'))==receipt['cnf_sha256'] and sha(HERE/(name+'.drup'))==receipt['proof_sha256']
    start=time.monotonic()
    try:
        p=subprocess.run([str(CHECK),str(HERE/(name+'.cnf')),str(HERE/(name+'.drup'))],capture_output=True,text=True,timeout=300,
                         creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        log=p.stdout+p.stderr;verified=any(line.strip()=='s VERIFIED' for line in p.stdout.splitlines());code=p.returncode;status='VERIFIED_UNSAT' if verified else 'CHECKER_REJECTED'
    except subprocess.TimeoutExpired as e:
        log=str(e.stdout or '')+str(e.stderr or '');verified=False;code=None;status='UNKNOWN_CHECK_BUDGET'
    (HERE/(name+'.check.log')).write_text(log,encoding='utf-8')
    out=dict(name=name,status=status,verified=verified,exit_code=code,seconds=time.monotonic()-start,
             cnf_sha256=receipt['cnf_sha256'],proof_sha256=receipt['proof_sha256'],checker_sha256=sha(CHECK),log_sha256=sha(HERE/(name+'.check.log')))
    save(name+'.check.json',out);return out


def batch(tasks,kind):
    results=[]
    with ProcessPoolExecutor(max_workers=8) as pool:
        futures=[pool.submit(worker,t) for t in tasks]
        for f in as_completed(futures):
            r=f.result();results.append(r);print(r['name'],r['status'],round(r['native_seconds'],3),'conflicts',r['stats']['conflicts'],flush=True);save(kind+'.progress.json',results)
    return sorted(results,key=lambda x:x['name'])


def plant(seed,signs,last):
    rng=random.Random(seed);pairs=list(itertools.permutations(range(9),2));chart=rng.sample(pairs,72);inverse={q:i for i,q in enumerate(chart)};ps=[]
    for bit in signs:
        while True:
            p=rng.sample(range(9),9)
            if encoding.sign(p)==bit:break
        ps.append(p)
    ps.append(last);full=[{x:inverse[action(p,q)] for x,q in enumerate(chart)} for p in ps];maps=[]
    for m,k in zip(full[:3],(26,28,27)):maps.append({c:m[c] for c in rng.sample([x for x in range(68) if m[x]<68],k)})
    m=full[-1];fixed=rng.sample([x for x in range(68) if m[x]==x],8)
    a=next(x for x in rng.sample(range(68),68) if m[x]<68 and m[m[x]]<68 and len({x,m[x],m[m[x]]})==3)
    d=next(x for x in rng.sample(range(68),68) if m[x]<68 and m[x]!=x and x not in (a,m[a],m[m[a]]) and m[x] not in (a,m[a],m[m[a]]))
    maps.append({**{x:x for x in fixed},a:m[a],m[a]:m[m[a]],d:m[d]});main={x:chart[x] for x in range(68)}
    replay(maps,main,ps,signs,last);return dict(seed=seed,chart=main,actions=ps,maps=maps)


def main():
    assert not (HERE/'result.json').exists();start=time.monotonic();rng=random.Random(744);tiny=[]
    pairs=list(itertools.permutations(range(3),2));perms=list(itertools.permutations(range(3)))
    for i in range(16):
        chart=rng.sample(pairs,6);inverse={p:c for c,p in enumerate(chart)};p=rng.choice([p for p in perms if encoding.sign(p)])
        last=[0,1,2] if i%2==0 else [1,2,0];maps=[{x:inverse[action(q,z)] for x,z in enumerate(chart)} for q in (p,last)]
        if i>=8:maps[-1]=dict(enumerate([1,0,2,3,4,5]))
        count=sum(all(action(last,q[x])==q[y] for x,y in maps[-1].items()) and any(all(action(p,q[x])==q[y] for x,y in maps[0].items()) for p in perms if encoding.sign(p)) for q in itertools.permutations(pairs))
        r=worker((f'tiny{i:02}',3,list(range(6)),maps,[1],last,not bool(count),15,None));assert r['status']==('SAT' if count else 'UNSAT')
        checked=check_proof(r) if not count else None
        if checked:assert checked['verified']
        tiny.append(dict(maps=maps,last=last,valid_charts=count,receipt=r,check=checked));print(r['name'],r['status'],flush=True)
    bad=subprocess.run([str(CHECK),str(ROOT/'experiments/ordered_unsat_proof/invalid.cnf'),str(ROOT/'experiments/ordered_unsat_proof/invalid.drat')],capture_output=True,text=True,timeout=30,
                       creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));assert not any(x.strip()=='s VERIFIED' for x in bad.stdout.splitlines())
    cases=[dict(index=i,signs=[1,a,b],last=last) for i,(a,b,last) in enumerate(itertools.product((0,1),(0,1),STUTTERS))]
    sources=[plant(744000+c['index'],c['signs'],c['last']) for c in cases];save('sources.json',sources)
    source_tasks=[(f'source{c["index"]}',9,list(range(68)),s['maps'],c['signs'],c['last'],False,180,s) for c,s in zip(cases,sources)]
    controls=batch(source_tasks,'controls')
    paths=[ROOT/'data/corpus.json',ROOT/'experiments/twisted_extension_reduction/result.json',HERE/'PLAN.md',HERE/'encoding.py',Path(__file__),CHECK,ROOT/'experiments/ordered_unsat_proof/drat-trim.c']
    out=dict(hashes={str(p.relative_to(ROOT)):sha(p) for p in paths},tiny=tiny,cases=cases,sources_sha256=sha(HERE/'sources.json'),controls=controls,actual=[],checks=[],complete=False)
    save('result.json',out)
    if not all(r['status']=='SAT' for r in controls):out.update(complete=True,stop='positive case-recovery gate failed',seconds=time.monotonic()-start);save('result.json',out);return
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    fullmaps=[dict(zip(raw[a][s:e],raw[b][t:t+e-s])) for a,s,e,b,t in W];labels=json.loads((ROOT/'experiments/twisted_extension_reduction/result.json').read_bytes())['labels']
    maps=[{c:d for c,d in m.items() if c in labels} for m in fullmaps];out.update(actual_labels=labels,actual_maps=maps)
    tasks=[(f'actual{c["index"]}',9,labels,maps,c['signs'],c['last'],True,180,None) for c in cases]
    out['actual']=batch(tasks,'actual');save('result.json',out)
    with ProcessPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(check_proof,r) for r in out['actual']]
        for f in as_completed(futures):
            v=f.result();out['checks'].append(v);print(v['name'],v['status'],round(v.get('seconds',0),3),flush=True);save('result.json',out)
    out.update(complete=True,certified=all(v['verified'] for v in out['checks']) and len(out['checks'])==8,seconds=time.monotonic()-start)
    save('result.json',out)


if __name__=='__main__':main()
