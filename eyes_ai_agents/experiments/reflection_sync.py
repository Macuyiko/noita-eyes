"""Free-layout cut relaxation with optional equal physical state at selected ciphertext cells."""
import hashlib,json,itertools
from concurrent.futures import ProcessPoolExecutor
from reflection_free_layout import ROOT
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
def check(rows,stride,ties,depth,cap,n=83,physical=False):
    pool=IDPool();cs=[];seen=set()
    def rank(c,x):return pool.id(('rank',c,x))
    def at(m,t,q):return pool.id(('at',m,t,q))
    def side(c,q):return pool.id(('side',c,q))
    def amo(xs):cs.extend(CardEnc.atmost(xs,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    syms={c for r in rows for c in r[:depth]}
    for c in syms:
        v=[rank(c,x) for x in range(n)];cs.append(v);amo(v)
    for x in range(n):amo([rank(c,x) for c in syms])
    reach={}
    for m,row in enumerate(rows):
        qs={m*stride%n};cs.append([at(m,0,next(iter(qs)))])
        for t,c in enumerate(row[:depth]):
            sign=(-1)**t
            reach[m,t]=qs
            for q in qs:
                s=rank(c,q);l=side(c,q);p=-at(m,t,q)
                cs.extend([[p,s,sign*l],[p,s,at(m,t+1,q)],[p,-s,at(m,t+1,(q+sign)%n)]])
                if (c,q) not in seen:
                    cs.extend([[-rank(c,(q+1)%n),-l],[-rank(c,(q-1)%n),l]])
                    seen.add((c,q))
            qs=qs|{(q+sign)%n for q in qs}
    for a,b,t in ties:
        assert rows[a][t]==rows[b][t]
        qa,qb=reach[a,t],reach[b,t]
        for q in qa:
            # Forbid the actual trajectory of b from being anywhere else.
            for z in qb-{q}:cs.append([-at(a,t,q),-at(b,t,z)])
    if physical:
        def head(x):return pool.id(('head',x))
        cs.append([-head(1)])
        for h in range(1,(n+1)//2):
            cs.extend([[head(h),head(n-h)],[-head(h),-head(n-h)]])
        for c,q in seen:
            l=side(c,q)
            for h in range(1,n):
                z=-rank(c,(q+h)%n)
                cs.extend([[z,-l,head(h)],[z,l,-head(h)]])
    with Solver(name='cadical195',bootstrap_with=cs) as sol:
        sol.conf_budget(cap)
        status=sol.solve_limited()
        res={'status':status,'conflicts':sol.accum_stats()['conflicts']}
        if status:
            model={i for i in sol.get_model() if i>0}
            ranks={c:next(i for i in range(n) if rank(c,i) in model) for c in syms}
            paths=[]
            for m,row in enumerate(rows):
                q=m*stride%n;path=[]
                for t,c in enumerate(row[:depth]):
                    path.append(q)
                    if ranks[c]==q:q=(q+(-1)**t)%n
                paths.append(path)
            assert all(paths[a][t]==paths[b][t] for a,b,t in ties)
            if physical:
                used=set();decoded=[]
                for m,row in enumerate(rows):
                    seq=[((-1)**t*(ranks[c]-paths[m][t]))%n for t,c in enumerate(row[:depth])]
                    decoded.append(seq);used.update(seq)
                used.discard(0)
                assert 1 not in used and all((-h)%n not in used for h in used)
                res.update(ranks=ranks,heads=sorted(used),decoded=decoded)
        return res
def task(args):
    framing,policy,s,rows,ties,d,budget=args
    return framing,policy,s,check(rows,s,ties,d,budget)
def tiny():
    # Physical two-panel positive with a merger: before the first read the same
    # card is at the separator and ordinary head -1 respectively.
    n=5;rows=[]
    for m in range(2):
        deck=list(range(m,n))+list(range(m));row=[]
        for h in ([0,2,2,0] if m==0 else [4,2,2,0]):
            row.append(deck[h]);deck=[deck[((h==0)-i)%n] for i in range(n)]
        rows.append(row)
    assert rows[0]==rows[1]
    assert check(rows,1,[(0,1,1)],4,10000,n)['status']
    assert check(rows,1,[(0,1,0)],4,10000,n)['status'] is False
    return rows
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs=list(json.loads(raw)['full'].values())[:8]
    priors=[json.loads((ROOT/'experiments'/f).read_bytes()) for f in ('reflection_free_layout.json','reflection_free_deeper.json')]
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(__file__ and open(__file__,'rb').read()).hexdigest(),'tiny':tiny(),'runs':{}}
    jobs=[]
    for trim in range(2):
        rows=[r[trim:] for r in rs];k=str(trim)
        excluded={int(s) for j in [priors[0]['tests'],*priors[1].values()] for s,v in j[k].items() if v['status'] is False}
        e1=(0,1,24-trim);e4=(6,7,20-trim)
        for policy,ties in [('first',[e1]),('both',[e1,e4]),('triple',[(0,1,24-trim),(1,2,24-trim)])]:
            out['runs'][f'{trim}_{policy}']={'prior':sorted(excluded),'geometry':[],'tested':{}}
            for s in set(range(83))-excluded:
                if any(min((s*(a-b))%83,(s*(b-a))%83)>t for a,b,t in ties):
                    out['runs'][f'{trim}_{policy}']['geometry'].append(s)
                else:jobs.append((trim,policy,s,rows,ties,32,8000))
    with ProcessPoolExecutor(max_workers=8) as ex:
        for trim,policy,s,v in ex.map(task,jobs):out['runs'][f'{trim}_{policy}']['tested'][s]=v
    for name,r in out['runs'].items():
        print(name,[(k,[s for s,v in r['tested'].items() if v['status'] is k]) for k in [True,None]],flush=True)
    (ROOT/'experiments/reflection_sync.json').write_text(json.dumps(out))
