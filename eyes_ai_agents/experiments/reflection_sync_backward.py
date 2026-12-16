"""Bidirectional state encoding for the reflection model, raw0 common cut root."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib,json,random
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
from reflection_sync import ROOT,tiny
from reflection_sync_cross import brute

def encode(rows,stride,ties,depth,n=83,pinned=None):
    pool=IDPool();cs=[];pairs=set()
    def rank(c,x):return pool.id(('r',c,x))
    def head(h):return pool.id(('h',h))
    def ordinary(c,q):return pool.id(('o',c,q))
    def at(m,t,q):return pool.id(('a',m,t,q))
    def amo(xs):cs.extend(CardEnc.atmost(xs,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    syms={c for r in rows for c in r[:depth]}
    for c in syms:
        xs=[rank(c,x) for x in range(n)];cs.append(xs);amo(xs)
    for x in range(n):amo([rank(c,x) for c in syms])
    reach={}
    for m,row in enumerate(rows):
        qs={m*stride%n};cs.append([at(m,0,next(iter(qs)))])
        for t,c in enumerate(row[:depth]):
            g=(-1)**t
            nq=qs|{(q+g)%n for q in qs};reach[m,t]=qs
            for q in qs:
                x=at(m,t,q);z=rank(c,q);l=ordinary(c,q)
                cs.extend([[-x,z,g*l],[-x,z,at(m,t+1,q)],[-x,-z,at(m,t+1,(q+g)%n)]])
                pairs.add((c,q))
            for q in nq:
                y=at(m,t+1,q);p=(q-g)%n
                cs.append([-y,-rank(c,q)])
                # If c did not start at p the step can only have held q fixed.
                cs.append([-y,rank(c,p)]+([at(m,t,q)] if q in qs else []))
                cs.append([-y]+([at(m,t,q)] if q in qs else [])+([at(m,t,p)] if p in qs else []))
            amo([at(m,t+1,q) for q in nq]);qs=nq
    for a,b,t in ties:
        assert rows[a][t]==rows[b][t]
        for m,k in [(a,b),(b,a)]:
            for q in reach[m,t]:
                cs.append([-at(m,t,q)]+([at(k,t,q)] if q in reach[k,t] else []))
    cs.append([-head(1)])
    for h in range(1,(n+1)//2):cs.extend([[head(h),head(n-h)],[-head(h),-head(n-h)]])
    for c,q in sorted(pairs):
        l=ordinary(c,q)
        for h in range(1,n):
            x=-rank(c,(q+h)%n)
            cs.extend([[x,-l,head(h)],[x,l,-head(h)]])
    if pinned:
        for c,x in pinned['ranks'].items():cs.append([rank(int(c),x)])
        for h in pinned['heads']:cs.append([head(h)])
    return cs,pool,syms

def run(rows,s,ties,d,cap,n=83,pinned=None):
    cs,p,syms=encode(rows,s,ties,d,n,pinned)
    with Solver(name='cadical195',bootstrap_with=cs) as sol:
        sol.conf_budget(cap);status=sol.solve_limited()
        res={'status':status,'conflicts':sol.accum_stats()['conflicts']}
        if status:
            model={i for i in sol.get_model() if i>0}
            ranks={c:next(x for x in range(n) if p.id(('r',c,x)) in model) for c in syms}
            heads=[x for x in range(1,n) if p.id(('h',x)) in model]
            deck=[None]*n
            for c,x in ranks.items():deck[x]=c
            missing=iter([c for c in range(n) if c not in ranks]);deck=[next(missing) if c is None else c for c in deck]
            hs=[]
            for m,row in enumerate(rows):
                shift=m*s%n;local=deck[shift:]+deck[:shift];seq=[]
                for c in row[:d]:
                    h=local.index(c);assert h==0 or h in heads;seq.append(h)
                    nxt=[None]*n
                    for x,card in enumerate(local):nxt[(int(h==0)-x)%n]=card
                    local=nxt
                hs.append(seq)
            assert all(hs[a][t]==hs[b][t] for a,b,t in ties)
            res.update(deck=deck,heads=heads,reads=hs)
        return res
def job(args):
    s,rs,d,cap,pin=args
    return s,run(rs,s,[(0,1,24),(6,7,20)],d,cap,pinned=pin)
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rows=list(json.loads(raw)['full'].values())[:8]
    pri=json.loads((ROOT/'experiments/reflection_sync_cross.json').read_bytes())['raw0']
    rng=random.Random(1480)
    for _ in range(40):
        rs=[[rng.randrange(5) for t in range(4)] for m in range(2)]
        k=rng.randrange(4);rs[1][k]=rs[0][k];ties=[(0,1,k)];s=rng.randrange(5)
        assert brute(rs,s,ties,5)==run(rs,s,ties,4,2000,n=5)['status']
    assert run(tiny(),1,[(0,1,1)],4,2000,n=5)['status']
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'tiny':40,'frame':'raw0 first eight','runs':{}}
    with ProcessPoolExecutor(max_workers=8) as ex:
        for label,depth,cap in [('pinned',40,10000),('free',40,50000)]:
            jobs=[(int(s),rows,depth,cap,v if label=='pinned' else None) for s,v in pri.items() if v['status'] is True or (label=='free' and v['status'] is None)]
            res=dict(ex.map(job,jobs));out['runs'][label]=res
            print(label,[(s,v['status']) for s,v in res.items()],flush=True)
            (ROOT/'experiments/reflection_sync_backward.json').write_text(json.dumps(out))
