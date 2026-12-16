from lag_uniform import *
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
from concurrent.futures import ProcessPoolExecutor
import time
file=Path(__file__)
R={k:r[1:]for k,r in D.items()}
def play(deck,seq,S,decode=False):
    a=deck[:];last=None;r=[]
    for q in seq:
        h=a.index(q) if decode else q
        assert h<37
        r.append(h if decode else a[h])
        if last!=None:a[last],a[h]=a[h],a[last]
        a=a[-S:]+a[:-S];last=h
    return r
def generate(S):
    rng=random.Random(2235+S)
    d=list(range(83));rng.shuffle(d);heads={}
    for k,r in R.items():
        path=()
        for c in r:
            if path not in heads:
                a=list(range(37));rng.shuffle(a);heads[path]=a,{}
            a,b=heads[path]
            if c not in b:b[c]=a.pop()
            path=path+(c,)
    pt={k:[heads[tuple(r[:t])][1][v]for t,v in enumerate(r)]for k,r in R.items()}
    return d,{k:play(d,p,S)for k,p in pt.items()}
def test(args):
    S,trial=args;d,rows=generate(S)if trial else (None,R)
    sol=Solver(name='cadical195');add=sol.add_clause;pool=IDPool()
    def exact(n):
        q=[pool.id()for _ in range(n)]
        add(q)
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
        return q
    def bits():return [pool.id()for _ in range(7)]
    def val(c):return [1 if (c>>i)&1 else -1 for i in range(7)]
    root=[bits()for _ in range(83)]
    cards=[exact(83)for _ in range(83)]
    for h in range(83):
        add([r[h]for r in cards])
        for c in range(83):
            for i,b in enumerate(val(c)):add([-cards[h][c],root[h][i]*b])
    tree={(): (root,None)}
    for k,r in rows.items():
        path=()
        for i,c in enumerate(r):
            new=path+(c,)
            if new not in tree:
                a,p=tree[path];h=exact(37);b=a[:]
                other=bits()
                for j,u in enumerate(h):
                    for z,t in zip(a[j],val(c)):add([-u,z*t])
                    if p is None:continue
                    b[j]=bits()
                    for z,w,t,g in zip(a[j],b[j],val(c),other):
                        add([-p[j],-z,g]);add([-p[j],z,-g])
                        add([-p[j],w*t])
                        add([-u,-g,w]);add([-u,g,-w])
                        add([p[j],u,-z,w]);add([p[j],u,z,-w])
                tree[new]=(b[-S:]+b[:-S],h)
            path=new
            for gap in (2,3):
                if i>gap and r[i-gap]==c:
                    for j,u in enumerate(tree[path[:-gap-1]][1]):
                        l=(j+S*gap)%83
                        add([-u,h0] if l<37 and (h0:=tree[path][1][l]) else [-u])
    def solve(limit,assume):
        sol.conf_budget(limit);t=time.monotonic();q=sol.solve_limited(assumptions=assume)
        res=dict(status=str(q),elapsed=time.monotonic()-t,stats=sol.accum_stats())
        if q:
            m=set(sol.get_model());deck=[next(i for i,v in enumerate(row)if v in m)for row in cards]
            for k,r in rows.items():assert play(deck,play(deck,r,S,True),S)==r
            res['deck']=deck
        return res
    out=dict(shift=S,plant=trial,nvars=sol.nof_vars(),clauses=sol.nof_clauses())
    out['blind']=solve(30000,[])
    if trial:
        out['pinned']=solve(30000,[cards[h][c]for h,c in enumerate(d)])
        assert out['pinned']['status']=='True'
    sol.delete()
    print(S,trial,out['blind']['status'],flush=True)
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3)as ex:
        data=list(ex.map(test,[(s,b)for b in (True,False)for s in (37,38,39)]))
    file.with_suffix('.json').write_text(json.dumps(dict(results=data,coordinates='raw zero-based header-inclusive [1,end)',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in [file,C]+[file.with_name(x)for x in ['lag_uniform.py','lag_neighbor.py','branch_phase.py','branch_min.py']]}),indent=1))
