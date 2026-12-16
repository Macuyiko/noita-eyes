from weak_gap import *
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
Z=Path(__file__)
weak=Z.with_name('weak_gap.json')
schedules=[x['ab'] for x in json.loads(weak.read_bytes())['results'] if 'key'in x]
def solve(p,a,b,cap=20000,panels=(),n=0):
    tr={'W1':a,'E2':b}
    def h(u,x):
        k,t=u;s=tr[k]
        return (x-t if t<=s else p[(x-s)%83]+s+1-t)%83
    occ=[[] for _ in range(83)]
    for k in tr:
        for i,c in enumerate(D[k]):occ[c].append((k,i))
    s=Cadical195();add=s.add_clause
    # Slots 1..83 encode readable indices, 84..166 select the one adjacent pair
    top=166
    def one(opts):
        nonlocal top
        add(opts)
        if len(opts)<2:return
        f=CardEnc.atmost(opts,1,top_id=top)
        top=f.nv;s.append_formula(f.clauses)
    add([1]);add([-1-p[0]])
    one(list(range(85,167)))
    for i in range(1,83):add([-i,-i-1,84+i])
    X=[];rows=[[] for i in range(83)]
    for c,us in enumerate(occ):
        row={}
        for x in range(83):
            if any((h(u,x)==0)!=(tr[u[0]]==u[1]) for u in us):continue
            R={h(u,x) for u in us}|{0}
            if p[0] in R or sum(y-1 in R for y in R)>1:continue
            top+=1;row[x]=top;rows[x].append(top)
            for y in R:add([-top,y+1])
        one(list(row.values()));X.append(row)
    for row in rows:one(row)
    for u,v in eq+[(('E2',27),('E2',33))]:
        target={h(v,x):lit for x,lit in X[get(v)].items()}
        for x,lit in X[get(u)].items():
            y=h(u,x)
            add([-lit,target[y]] if y in target else [-lit])

    for k in panels:
        prior=[]
        for t,c in enumerate(D[k][:n]):
            for x,lit in X[c].items():
                add(prior+[-lit,1+(x-t)%83])
            if t in X[c]:prior.append(X[c][t])
    s.conf_budget(cap)
    answer=s.solve_limited()
    uncapped=str(answer)
    if answer:
        f=CardEnc.atmost(list(range(1,84)),37,top_id=top,encoding=EncType.cardnetwrk)
        s.append_formula(f.clauses);s.conf_budget(cap)
        answer=s.solve_limited()
    r=dict(ab=[a,b],guard=uncapped,status=str(answer),conflicts=s.accum_stats()['conflicts'])
    if answer:
        m=set(s.get_model());deck=[None]*83
        for c,row in enumerate(X):
            deck[next(x for x,v in row.items() if v in m)]=c
        key=[deck,p,[i for i in range(83) if i+1 in m]]
        r.update(key=key,kept=replay(key,a,b),keysha=sha(json.dumps(key).encode()))
    s.delete()
    return r
def batch(q):
    p,tests=q
    return dict(p=p,results=[solve(p,*ab) for ab in tests])
if __name__=='__main__':
    source=Z.with_name('seed_weak.json')
    rng=random.Random(2197)
    q=[(x['key'][1],[[t for k,t in x['events']]]) for x in jobs]
    q.extend((x['P'],schedules) for x in json.loads(source.read_bytes())['results'])
    q.extend((rng.sample(range(83),83),schedules) for _ in range(12))
    with ProcessPoolExecutor(8) as pool:
        r=[]
        for i,x in enumerate(pool.map(batch,q)):
            print(i,Counter((y['guard'],y['status']) for y in x['results']),flush=True)
            r.append(x)
    files=[C,J,V,Z,weak,source,Z.with_name('weak_gap.py'),Z.with_name('fresh_clock.py'),Z.with_name('column_orbit.py')]
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='W1 E2 raw0 full 47 links, one double pair',seed=2197,cap=20000,psha=sha(json.dumps(q).encode()),results=r))+'\n')
