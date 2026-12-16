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
import gauge
import rup
import pysat
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def transport(rows):
    paths={}
    for name,row in rows.items():
        board=[-1]+list(range(83)); blank=0; path=[]
        for c in row:
            target=board.index(c); path.append((blank,target)); board[blank],board[target]=board[target],board[blank]; blank=target
        paths[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        m={}
        for k in range(e-s):
            for x,y in zip(paths[a][s+k],paths[b][t+k]):
                assert x not in m or m[x]==y
                m[x]=y
        assert len(set(m.values()))==len(m); maps.append(m)
    return maps


def induced(chart,p,n):
    inverse={mask:i for i,mask in enumerate(chart)}
    return {x:inverse[sum(1<<p[c] for c in range(n) if mask>>c&1)] for x,mask in enumerate(chart)}


def tiny():
    rng=random.Random(727); records=[]; n=4; masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
    for j in range(256):
        chart=[7]+rng.sample(masks[1:],3); p=rng.sample(range(n),n); last=rng.sample(range(n),n)
        maps=[]
        for action in (p,last):
            full=induced(chart,action,n); domain=sorted(rng.sample(range(4),rng.randint(1,4)))
            maps.append({x:full[x] for x in domain} if j%2==0 else dict(zip(domain,rng.sample(range(4),len(domain)))))
        expected=False
        for tail in itertools.permutations(masks[1:]):
            candidate=[7]+list(tail); fixedmap=induced(candidate,last,n)
            if any(fixedmap[x]!=y for x,y in maps[1].items()): continue
            if any(all(induced(candidate,other,n)[x]==y for x,y in maps[0].items()) for other in itertools.permutations(range(n))): expected=True; break
        m=encoding.build(n,maps,last)
        with Solver(name='g4',bootstrap_with=m['clauses'],with_proof=True) as s:
            got=s.solve(); proof=s.get_proof() if not got else None
            assert got==expected
        checked=rup.verify(m['top'],m['clauses'],proof,seconds=30) if not got else None
        records.append({'n':n,'maps':maps,'last':last,'expected':expected,'rup':checked})
    n=5; masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
    for j in range(64):
        chart=[7]+rng.sample(masks[1:],9); p=rng.sample(range(n),n); last=rng.sample(range(n),n); maps=[]
        for action in (p,last):
            full=induced(chart,action,n); domain=sorted(rng.sample(range(10),rng.randint(3,10)))
            maps.append({x:full[x] for x in domain} if j%2==0 else dict(zip(domain,rng.sample(range(10),len(domain)))))
        expected=all(induced(chart,last,n)[x]==y for x,y in maps[1].items()) and any(all(induced(chart,other,n)[x]==y for x,y in maps[0].items()) for other in itertools.permutations(range(n)))
        m=encoding.build(n,maps,last,fixed=chart)
        with Solver(name='g4',bootstrap_with=m['clauses'],with_proof=True) as s:
            got=s.solve(); proof=s.get_proof() if not got else None; assert got==expected
        checked=rup.verify(m['top'],m['clauses'],proof,seconds=30) if not got else None
        records.append({'n':n,'maps':maps,'last':last,'chart':chart,'expected':expected,'rup':checked})
    return records


def actions_from_source(source):
    allowed=[t for t in itertools.combinations(range(9),3) if t not in ((0,1,2),(3,4,5),(0,3,4),(0,1,3))]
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
    truth=[7]+[masks[source['initial_board'].index(c)] for c in range(83)]; actions=actions_from_source(source)
    chart,h=gauge.canonicalize(truth,actions[-1]); conjugated=[list(gauge.conjugate(p,tuple(h[c] for c in range(9)))) for p in actions]
    m=encoding.build(9,maps,conjugated[-1]); values=encoding.assignment(m,chart,conjugated)
    selected=set(values); assert all(any(lit in selected for lit in clause) for clause in m['clauses'])
    return {'chart':chart,'actions':conjugated,'rename':h,'variables':m['top'],'clauses':len(m['clauses']),
            'cnf_sha256':hashlib.sha256(encoding.dimacs(m)).hexdigest(),'assignment_sha256':hashlib.sha256(json.dumps(values).encode()).hexdigest()}


def worker(task):
    name,index,maps,last,limit,deadline=task; started=time.monotonic(); prefix=f'{name}_{index:03}'
    stop=HERE/f'{name}.stop'; model=encoding.build(9,maps,last); content=encoding.dimacs(model)
    cnfpath=HERE/f'{prefix}.cnf.gz'
    if not cnfpath.exists():
        with gzip.open(cnfpath,'wb') as f: f.write(content)
    remaining=min(limit,deadline-time.time())
    result={'index':index,'last':last,'limit':limit,'cnf_sha256':hashlib.sha256(content).hexdigest(),
            'variables':model['top'],'clauses':len(model['clauses']),'solver_version':pysat.__version__}
    if remaining<=.01 or stop.exists(): return dict(result,status='UNKNOWN_NOT_STARTED',seconds=time.monotonic()-started)
    with Solver(name='g4',bootstrap_with=model['clauses'],with_proof=True) as solver:
        done=threading.Event()
        def interrupt():
            end=time.monotonic()+remaining
            while not done.wait(.02):
                if time.monotonic()>=end or stop.exists(): solver.interrupt(); return
        timer=threading.Thread(target=interrupt,daemon=True); timer.start()
        try: status=solver.solve_limited(expect_interrupt=True)
        finally: done.set(); timer.join()
        result['status']='SAT' if status else 'UNSAT' if status is False else 'UNKNOWN'
        result['stats']=solver.accum_stats()
        if status:
            witness=solver.get_model(); path=HERE/f'{prefix}.model.json'
            path.write_text(json.dumps(witness)+'\n'); result['model_sha256']=sha(path)
        elif status is False:
            proof=solver.get_proof(); path=HERE/f'{prefix}.drup.gz'
            with gzip.open(path,'wt',encoding='ascii',newline='\n') as f: f.write('\n'.join(proof)+'\n' if proof else '')
            result['proof_lines']=len(proof); result['proof_sha256']=sha(path)
    result['seconds']=time.monotonic()-started
    (HERE/f'{prefix}_t{limit}.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def phase(name,maps,cases):
    started=time.monotonic(); deadline=time.time()+180; pending=list(range(len(cases))); terminal={}; trace=[]; status='UNKNOWN_BUDGET'
    assert not (HERE/f'{name}.stop').exists()
    for limit in (2,8,32,128):
        if not pending or time.time()>=deadline: break
        with ProcessPoolExecutor(max_workers=16) as pool:
            futures={pool.submit(worker,(name,index,maps,cases[index],limit,deadline)):index for index in pending}
            for future in as_completed(futures):
                r=future.result(); trace.append(r)
                if r['status'] in ('SAT','UNSAT'): terminal[r['index']]=r
                if r['status']=='SAT':
                    status='SAT'; (HERE/f'{name}.stop').write_text('SAT\n')
                print(name,'case',r['index'],'t',limit,r['status'],'sec',round(r['seconds'],3),flush=True)
        pending=[i for i in pending if i not in terminal]
        if status=='SAT': break
        if not pending: status='ALL_CASES_UNSAT'; break
    result={'name':name,'status':status,'seconds':time.monotonic()-started,'budget':180,'max_workers':16,
            'cases':cases,'maps':maps,'trace':trace,'terminal':{str(k):v for k,v in terminal.items()},'unresolved_cases':pending}
    (HERE/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n'); return result


def main():
    assert not (HERE/'result.json').exists(),'frozen run already has a receipt'
    started=time.monotonic(); small=tiny(); (HERE/'tiny.json').write_text(json.dumps(small,indent=2)+'\n')
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']; assert sum(map(len,corpus.values()))==1036
    sourcepath=ROOT/'experiments/moving_triple_blank/sources.json'; sources=json.loads(sourcepath.read_text())
    oldpath=ROOT/'experiments/moving_triple_cycle_types/result.json'; old=json.loads(oldpath.read_text())
    tablepath=ROOT/'experiments/canonical_triple_action/canonical_tables.json'; allcases=json.loads(tablepath.read_text())['9']
    def cardtype(p):
        left=set(range(9)); lengths=[]
        while left:
            x=min(left); seen=[]
            while x not in seen: seen.append(x); x=p[x]
            left.difference_update(seen); lengths.append(len(seen))
        return sorted(lengths)
    phasespec=[]
    for index,(name,rows) in enumerate([('actual',corpus)]+[(f'source_{j}',s['panels']) for j,s in enumerate(sources)]):
        maps=transport(rows); assert maps==[{int(k):v for k,v in m.items()} for m in old['phases'][index]['result']['maps']]
        allowed=old['phases'][index]['result']['records'][-1]['allowed']
        cases=[p for p in allcases if cardtype(p) in allowed]; phasespec.append((name,maps,cases))
    assert len(phasespec[0][2])==9
    known=[supplied(s,phasespec[j+1][1]) for j,s in enumerate(sources)]
    (HERE/'supplied.json').write_text(json.dumps(known,indent=2)+'\n')
    paths=[ROOT/'data/corpus.json',sourcepath,oldpath,tablepath,ROOT/'experiments/canonical_triple_action/table_audit.json',HERE/'PLAN.md',HERE/'encoding.py',HERE/'run.py',HERE/'gauge.py',HERE/'rup.py',HERE/'tiny.json',HERE/'supplied.json']
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}; phases=[]
    for name,maps,cases in phasespec:
        phases.append(phase(name,maps,cases)); assert all(sha(ROOT/path)==digest for path,digest in hashes.items())
        (HERE/'result.json').write_text(json.dumps({'complete':len(phases)==3,'phases':phases,'hashes':hashes,'seconds':time.monotonic()-started},indent=2)+'\n')


if __name__=='__main__': main()
