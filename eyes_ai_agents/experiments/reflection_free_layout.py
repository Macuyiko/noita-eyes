"""Free-layout SAT test for fixed panel cuts under the two reflections."""
from collections import defaultdict
from pathlib import Path
import hashlib,json,subprocess
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
ROOT=Path(__file__).resolve().parents[1]
def test(rows,stride,depth,cap,full=False,seed=None,n=83):
    pool=IDPool()
    def rank(c,x):return pool.id(('rank',c,x))
    def head(x):return pool.id(('head',x))
    def side(c,q):return pool.id(('side',c,q))
    cs=[]
    symbols=set(c for r in rows for c in r[:depth])
    def amo(v):cs.extend(CardEnc.atmost(v,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    for c in symbols:
        v=[rank(c,x) for x in range(n)];cs.append(v);amo(v)
    for x in range(n):amo([rank(c,x) for c in symbols])
    cs.append([-head(1)])
    for x in range(1,(n+1)//2):
        cs.extend([[head(x),head(n-x)],[-head(x),-head(n-x)]])
    if seed:
        deck,heads=seed
        for c in symbols:cs.append([rank(c,deck.index(c))])
        for h in heads:cs.append([head(h)])
    pairs=set()
    for m,row in enumerate(rows):
        reached={m*stride%n}
        def at(t,q):return pool.id(('at',m,t,q))
        cs.append([at(0,next(iter(reached)))])
        for t,c in enumerate(row[:depth]):
            sign=(-1)**t
            for q in reached:
                x=-at(t,q);z=rank(c,q);l=side(c,q)
                cs.extend([[x,z,sign*l],[x,z,at(t+1,q)],[x,-z,at(t+1,(q+sign)%n)]])
                pairs.add((c,q))
            reached=reached|{(q+sign)%n for q in reached}
    for c,q in pairs:
        # Without a global layout, retain the forbidden +1 and permitted -1.
        for r in (1,n-1):cs.append([-rank(c,(q+r)%n),(-1 if r==1 else 1)*side(c,q)])
    def bind(c,q):
        l=side(c,q)
        for h in range(1,n):
            x=-rank(c,(q+h)%n)
            cs.extend([[x,-l,head(h)],[x,l,-head(h)]])
    if full:
        for c,q in pairs:bind(c,q)
    with Solver(name='cadical195',bootstrap_with=cs) as solver:
        solver.conf_budget(cap)
        status=solver.solve_limited()
        res={'status':status,'conflicts':solver.accum_stats()['conflicts'],'clauses':len(cs)}
        if status:
            model={i for i in solver.get_model() if i>0}
            ranks={c:next(x for x in range(n) if rank(c,x) in model) for c in symbols}
            used=set()
            for m,row in enumerate(rows):
                q=m*stride%n
                for t,c in enumerate(row[:depth]):
                    h=((-1)**t*(ranks[c]-q))%n
                    if h:used.add(h)
                    else:q=(q+(-1)**t)%n
            res['physical']=1 not in used and all((n-h) not in used for h in used)
            if full:assert res['physical']
            if res['physical']:res.update(ranks=ranks,heads=sorted(used))
        return res
def task(args):
    name,rows,s,d,cap,full=args
    return name,s,test(rows,s,d,cap,full)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    raw=(ROOT/'data/corpus.json').read_bytes()
    rows=list(json.loads(raw)['full'].values())[:8]
    js="const f=require('./experiments/reflection_stride.cjs');console.log(JSON.stringify([f.plant,f.root,f.heads]))"
    plant,deck,heads=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT))
    pinned=test(plant[:8],17,16,1000,True,(deck,heads))
    assert pinned['physical']
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'training':'first eight; header-inclusive and header-skipped','plantSHA256':hashlib.sha256(json.dumps([plant,deck,heads]).encode()).hexdigest(),'pinnedPlant':pinned,'tests':{}}
    jobs=[(str(trim),[r[trim:] for r in rows],s,32,1500,False) for trim in range(2) for s in range(83)]
    with ProcessPoolExecutor(max_workers=8) as ex:
        for name,s,res in ex.map(task,jobs):out['tests'].setdefault(name,{})[s]=res
    for name,results in out['tests'].items():print(name,{str(k):sum(v['status'] is k for v in results.values()) for k in (True,False,None)},flush=True)
    (ROOT/'experiments/reflection_free_layout.json').write_text(json.dumps(out))
