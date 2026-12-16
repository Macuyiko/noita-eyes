from concurrent.futures import ProcessPoolExecutor,as_completed
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
import threading
import time
import encoding
import rup
import pysat
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
ANCHORS=[sum(1<<c for c in t) for t in ((3,4,5),(0,3,4),(0,1,3))]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def induced(chart,p,n):
    inverse={mask:i for i,mask in enumerate(chart)}
    return {x:inverse[sum(1<<p[c] for c in range(n) if mask>>c&1)] for x,mask in enumerate(chart)}


def transport(rows):
    histories={}
    for name,row in rows.items():
        where=list(range(1,84)); blank=0; path=[]
        for c in row:
            target=where[c]; path.append((blank,target)); where[c],blank=blank,target
        histories[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(histories[a][s+k],histories[b][t+k])]
        m=dict(pairs); assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m); maps.append(m)
    return maps


def tiny():
    rng=random.Random(729); fixtures=[]
    for n,number in ((4,256),(5,64)):
        masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
        for j in range(number):
            chart=[7]+rng.sample(masks[1:],len(masks)-1); actions=[rng.sample(range(n),n) for _ in range(2)]; maps=[]
            for p in actions:
                full=induced(chart,p,n); domain=sorted(rng.sample(range(len(masks)),rng.randint(1,len(masks))))
                values=[full[x] for x in domain] if j%2==0 else [rng.randrange(len(masks)) for _ in domain]
                maps.append(dict(zip(domain,values)))
            fixed=chart if n==5 else None; anchor=chart[1] if fixed else 11
            choices=[chart] if fixed else ([7]+list(tail) for tail in itertools.permutations(masks[1:]) if tail[0]==anchor)
            expected=False
            for candidate in choices:
                if all(any(all(induced(candidate,p,n)[x]==y for x,y in m.items()) for p in itertools.permutations(range(n))) for m in maps):expected=True;break
            model=encoding.build(n,maps,anchor,fixed)
            with Solver(name='g4',bootstrap_with=model['clauses'],with_proof=True) as solver:
                got=solver.solve(); assert got==expected
                proof=solver.get_proof() if not got else None
            checked=rup.verify(model['top'],model['clauses'],proof,seconds=30) if not got else None
            fixtures.append({'n':n,'maps':maps,'anchor':anchor,'fixed':fixed,'expected':expected,'rup':checked})
    return fixtures


def gauge_check():
    triples=list(itertools.combinations(range(9),3)); masks=[sum(1<<c for c in t) for t in triples]
    groups=[]
    for anchor in ANCHORS:
        orbit=set()
        for front in itertools.permutations(range(3)):
            for tail in itertools.permutations(range(3,9)):
                h=front+tail; orbit.add(sum(1<<h[c] for c in range(9) if anchor>>c&1))
        groups.append(sorted(orbit))
    assert list(map(len,groups))==[20,45,18] and set.union(*(set(g) for g in groups))==set(masks)-{7}
    assert sum(map(len,groups))==83
    return groups


def source_actions(source):
    allowed=[p for p in itertools.combinations(range(9),3) if p not in ((0,1,2),(3,4,5),(0,3,4),(0,1,3))]
    def head(word):
        h=list(range(9))
        for command in word:
            p=allowed[command]; h=[h[i] for i in list(p)+[i for i in range(9) if i not in p]]
        return h
    actions=[]
    for a,s,e,b,t in WINDOWS:
        left,right=head(source['inputs'][a][:s]),head(source['inputs'][b][:t])
        actions.append([right[left.index(c)] for c in range(9)])
    return actions


def supplied(source,maps):
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)]
    truth=[7]+[masks[source['initial_board'].index(c)] for c in range(83)]
    anchor=ANCHORS[(truth[1]&7).bit_count()]; actions=source_actions(source)
    rename=None
    for front in itertools.permutations(range(3)):
        for tail in itertools.permutations(range(3,9)):
            h=front+tail
            if sum(1<<h[c] for c in range(9) if truth[1]>>c&1)==anchor:rename=h;break
        if rename is not None:break
    chart=[sum(1<<rename[c] for c in range(9) if mask>>c&1) for mask in truth]
    conjugated=[]
    for p in actions:
        q=[None]*9
        for c in range(9):q[rename[c]]=rename[p[c]]
        conjugated.append(q)
    checks=[]
    for drop in range(4):
        remaining=[m for i,m in enumerate(maps) if i!=drop]; model=encoding.build(9,remaining,anchor)
        values=encoding.assignment(model,chart,[p for i,p in enumerate(conjugated) if i!=drop]); signed=set(values)
        assert all(any(lit in signed for lit in clause) for clause in model['clauses'])
        checks.append({'drop':drop,'variables':model['top'],'clauses':len(model['clauses']),
                       'cnf_sha256':hashlib.sha256(encoding.dimacs(model)).hexdigest(),
                       'assignment_sha256':hashlib.sha256(json.dumps(values).encode()).hexdigest()})
    return {'chart':chart,'actions':conjugated,'rename':rename,'anchor':anchor,'checks':checks}


def worker(task):
    name,drop,index,maps,limit,deadline=task; start=time.monotonic(); prefix=f'{name}_drop{drop}_a{index}'; stop=HERE/f'{name}_drop{drop}.stop'
    remaining=min(limit,deadline-time.time())
    if remaining<=.01 or stop.exists():return {'drop':drop,'anchor_index':index,'status':'UNKNOWN_NOT_STARTED','limit':limit,'seconds':time.monotonic()-start}
    model=encoding.build(9,maps,ANCHORS[index]); raw=encoding.dimacs(model); cnfpath=HERE/f'{prefix}.cnf.gz'
    if not cnfpath.exists():
        with gzip.open(cnfpath,'wb') as f:f.write(raw)
    remaining=min(limit,deadline-time.time()); result={'drop':drop,'anchor_index':index,'anchor':ANCHORS[index],'limit':limit,
             'cnf_sha256':hashlib.sha256(raw).hexdigest(),'variables':model['top'],'clauses':len(model['clauses'])}
    with Solver(name='g4',bootstrap_with=model['clauses'],with_proof=True) as solver:
        done=threading.Event()
        def interrupt():
            end=time.monotonic()+max(.001,remaining)
            while not done.wait(.02):
                if time.monotonic()>=end or stop.exists():solver.interrupt();return
        timer=threading.Thread(target=interrupt,daemon=True);timer.start()
        try:status=solver.solve_limited(expect_interrupt=True)
        finally:done.set();timer.join()
        result['status']='SAT' if status else 'UNSAT' if status is False else 'UNKNOWN';result['stats']=solver.accum_stats()
        if status:
            path=HERE/f'{prefix}.model.json';path.write_text(json.dumps(solver.get_model())+'\n');result['model_sha256']=sha(path)
        elif status is False:
            proof=solver.get_proof();path=HERE/f'{prefix}.drup.gz'
            with gzip.open(path,'wt',encoding='ascii',newline='\n') as f:f.write('\n'.join(proof)+'\n' if proof else '')
            result['proof_lines']=len(proof);result['proof_sha256']=sha(path)
    result['seconds']=time.monotonic()-start;(HERE/f'{prefix}_t{limit}.json').write_text(json.dumps(result,indent=2)+'\n');return result


def phase(name,maps):
    start=time.monotonic();deadline=time.time()+180;terminal={};trace=[];groups={};pending=[(d,a) for d in range(4) for a in range(3)]
    assert not any((HERE/f'{name}_drop{d}.stop').exists() for d in range(4))
    for limit in (2,8,32,128):
        if not pending or time.time()>=deadline:break
        with ProcessPoolExecutor(max_workers=16) as pool:
            futures=[pool.submit(worker,(name,d,a,[m for i,m in enumerate(maps) if i!=d],limit,deadline)) for d,a in pending]
            for future in as_completed(futures):
                r=future.result();trace.append(r);key=f"{r['drop']}_{r['anchor_index']}"
                if r['status'] in ('SAT','UNSAT'):terminal[key]=r
                if r['status']=='SAT':groups[str(r['drop'])]='SAT';(HERE/f"{name}_drop{r['drop']}.stop").write_text('SAT\n')
                print(name,'drop',r['drop'],'anchor',r['anchor_index'],'t',limit,r['status'],round(r['seconds'],3),flush=True)
        for d in range(4):
            if str(d) not in groups and all(f'{d}_{a}' in terminal and terminal[f'{d}_{a}']['status']=='UNSAT' for a in range(3)):groups[str(d)]='ALL_ANCHORS_UNSAT'
        pending=[(d,a) for d,a in pending if str(d) not in groups and f'{d}_{a}' not in terminal]
    for d in range(4):groups.setdefault(str(d),'UNKNOWN_BUDGET')
    out={'name':name,'maps':maps,'groups':groups,'trace':trace,'terminal':terminal,'unresolved_cases':pending,'seconds':time.monotonic()-start,'budget':180,'max_workers':16}
    (HERE/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n');return out


def main():
    assert not (HERE/'result.json').exists(),'frozen receipt already present'
    start=time.monotonic();orbits=gauge_check();small=tiny()
    (HERE/'calibration.json').write_text(json.dumps({'anchor_orbits':orbits,'tiny':small},indent=2)+'\n')
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sourcepath=ROOT/'experiments/moving_triple_blank/sources.json';sources=json.loads(sourcepath.read_text())
    known=[supplied(s,transport(s['panels'])) for s in sources];(HERE/'supplied.json').write_text(json.dumps(known,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',sourcepath,HERE/'PLAN.md',HERE/'encoding.py',HERE/'run.py',HERE/'rup.py',HERE/'calibration.json',HERE/'supplied.json']
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths};phases=[]
    for name,rows in [('actual',corpus)]+[(f'source_{j}',s['panels']) for j,s in enumerate(sources)]:
        phases.append(phase(name,transport(rows)));assert all(sha(ROOT/p)==h for p,h in hashes.items())
        out={'complete':len(phases)==3,'phases':phases,'hashes':hashes,'seconds':time.monotonic()-start,'pysat':pysat.__version__}
        (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
