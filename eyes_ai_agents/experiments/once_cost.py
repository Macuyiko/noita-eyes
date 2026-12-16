from once_rank import *
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from concurrent.futures import ProcessPoolExecutor
B=Path(__file__)
def solve(task):
    data,m,pins,cap=task
    pool=IDPool();v=lambda *x:pool.id(x)
    s=Cadical195();add=s.add_clause
    def limit(xs,b):
        if len(xs)>b:s.append_formula(CardEnc.atmost(xs,b,vpool=pool,encoding=EncType.seqcounter).clauses)
    occ=defaultdict(list)
    for k,row in data.items():
        events=[];moves=set()
        for i,c in enumerate(row):
            a=v('evt',k,i);prior=v('prior',k,i);move=v('m',k,c)
            # d means no longer on the unmodified trajectory. Before or at event d is false.
            d=v('d',k,i)
            if not i:add([-prior])
            else:
                x=v('prior',k,i-1);y=events[-1]
                add([-x,prior]);add([-y,prior]);add([-prior,x,y])
            add([-a,-prior]);events.append(a)
            add([-d,prior]);add([-d,move]);add([d,-prior,-move])
            add([-a,v('root',i%83,c)])
            add([-v('root',i%83,c),d,a])
            occ[c].append((i%83,a,d,k,i));moves.add(move)
        limit(sorted(moves),m)
        if pins is not None:
            e,changed=pins[k]
            for i,z in enumerate(events):add([z if i==e else -z])
            for c in set(row):add([v('m',k,c) if c in changed else -v('m',k,c)])
    src=defaultdict(set);roots=defaultdict(set)
    for c,us in occ.items():
        for i,a,d,k,t in us:
            roots[i].add(v('root',i,c))
            for j,b,f,l,u in us:
                if (j-i)%83==1:
                    x=v('x',i,c)
                    add([d,f,a,x]);src[i].add(x)
        limit([v('root',i,c) for i in sorted({i for i,*_ in us})],1)
    for ls in roots.values():limit(sorted(ls),1)
    for ls in src.values():limit(sorted(ls),1)
    for c,us in occ.items():
        xs=[]
        for i in src:
            x=v('x',i,c)
            if x not in src[i]:continue
            xs.append(x)
            for j,a,d,k,t in us:
                u=(i-j)%83
                add([-x,d,v('read',u)])
                if u:add([-x,d,a,-v('read',(u-1)%83)])
                else:add([-x,d,-a])
        limit(xs,1)
    s.conf_budget(cap);z=s.solve_limited()
    r=dict(m=m,status=str(z),conflicts=s.accum_stats()['conflicts'])
    if z:
        model=set(s.get_model())
        r['events']={k:next((i for i in range(len(row)) if v('evt',k,i) in model),len(row)) for k,row in data.items()}
        r['moved']={k:sorted(c for c in set(row) if v('m',k,c) in model) for k,row in data.items()}
        r['risk']=[(i,c) for i in src for c in occ if v('x',i,c) in model]
    s.delete();return r
def plant(seed):
    rng=random.Random(seed)
    H=[0,5,6]+list(range(8,83,2))
    root=rng.sample(range(83),83)
    slots=rng.sample(range(1,83),2+seed%9)
    p=[(i-1)%83 for i in range(83)]
    for i,j in zip(slots,slots[1:]+slots[:1]):p[i]=(j-1)%83
    assert sum(h-1 in H for h in H)==1
    data={};pins={}
    for k,row in D.items():
        deck=root.copy();t=rng.randrange(len(row)+1);moved=[];data[k]=[]
        for i in range(len(row)):
            a=0 if i==t else rng.choice(H[1:])
            data[k].append(deck[a])
            if a:deck=deck[1:]+deck[:1]
            else:
                moved=[deck[j] for j in slots]
                deck=[deck[p.index(z)] for z in range(83)]
        pins[k]=(t,moved)
    return data,len(slots),pins,10000
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        controls=[plant(i) for i in range(30)]
        assert all(x['status']=='True' for x in pool.map(solve,controls))
        rec=[]
        for x in pool.map(solve,[(D,m,None,200000) for m in range(2,13)]):
            print(x['m'],x['status'],x['conflicts'],flush=True);rec.append(x)
    files=[Z,C,B,Z.with_name('fresh_clock.py')]
    B.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all nine raw0 full, no plaintext ties, one event per panel at most, one ordinary risk',controls=sha(json.dumps(controls).encode()),results=rec))+'\n')
