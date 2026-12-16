from lag_slot import *
f=Path(__file__)
saved=json.loads(f.with_name('lag_repair.json').read_bytes())
U=saved['W1']['inputs'][3:28]
def encode(rows,S,size=25,active=None,starts=(25,25),cases=(("W1",32),("E2",37))):
    solver=Solver(name='cadical195');add=solver.add_clause;pool=IDPool()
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
    common=[exact(37)for i in range(size)]
    last=exact(37);pp={}
    for (k,j),start in zip(cases,starts):
        a=root;p=last
        pp[k]=[p]+[exact(37)for i in range(j-start)]+[q if active is None or t in active[k] else exact(37)for t,q in enumerate(common)]
        for t,h in enumerate(pp[k][1:],start):
            c=rows[k][t];b=a[:];other=bits()
            for l,u in enumerate(h):
                for z,w in zip(a[l],val(c)):add([-u,z*w])
                b[l]=bits()
                for z,w,m,g in zip(a[l],b[l],val(c),other):
                    add([-p[l],-z,g]);add([-p[l],z,-g])
                    add([-p[l],w*m]);add([-u,-g,w]);add([-u,g,-w])
                    add([p[l],u,-z,w]);add([p[l],u,z,-w])
            a=b[-S:]+b[:-S];p=h
    def run(index,cap=30000):
        assumptions=[common[i][U[i]]for i in index]
        solver.conf_budget(cap)
        res=solver.solve_limited(assumptions=assumptions)
        if res is None:return 'cap',[]
        if not res:
            core=solver.get_core()or []
            return 'no',[i for i in index if common[i][U[i]]in core]
        m=set(solver.get_model())
        def chosen(q):return next(i for i,v in enumerate(q)if v in m)
        deck=[chosen(q)for q in cards]
        inputs={k:list(map(chosen,seq)) for k,seq in pp.items()}
        for (k,r),start in zip(inputs.items(),starts):
            a=deck[:]
            for t,(p,h)in enumerate(zip(r,r[1:]),start):
                assert a[h]==rows[k][t]
                a[p],a[h]=a[h],a[p];a=a[-S:]+a[:-S]
        return 'yes',dict(deck=deck,inputs=inputs)
    return solver,run
def plant(S,seed):
    rng=random.Random(seed);d=list(range(83));rng.shuffle(d);last=rng.randrange(37)
    out={}
    for k,t in [('W1',32),('E2',37)]:
        a=d[:];p=last;out[k]=[None]*25
        for h in [rng.randrange(37)for _ in range(t-25)]+U:
            out[k].append(a[h]);a[p],a[h]=a[h],a[p];p=h;a=a[-S:]+a[:-S]
    return out
if __name__=='__main__':
    for rows in [plant(38,2237),D]:
        sol,run=encode(rows,38);status,res=run(range(25))
        print(status,res if status!='yes' else 'replay',sol.accum_stats(),flush=True)
        if status=='no':
            q=res
            for i in reversed(res):
                if i not in q:continue
                st,r=run([j for j in q if j!=i],3000)
                if st=='no':q=r
                print(i,st,q,flush=True)
        sol.delete()
