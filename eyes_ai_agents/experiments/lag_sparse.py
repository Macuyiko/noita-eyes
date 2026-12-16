from branch_phase import *
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
import random
f=Path(__file__)
def simulate(S,trig,seed,base):
    rng=random.Random(seed)
    deck=rng.sample(range(83),83)
    H=[0]
    for v in rng.sample(range(2,82),80):
        if v-1 not in H and v+1 not in H:H.append(v)
    tree={};assign={};rows={}
    for k,r in D.items():
        d=deck[:];out=r[:base];p=None;path=()
        for c in r[base:]:
            if path not in tree:tree[path]=rng.sample(H,len(H)),{}
            heads,child=tree[path]
            if c not in child:
                if next(iter(trig)) in heads and rng.random()<0.45:child[c]=next(iter(trig));heads.remove(child[c])
                else:child[c]=heads.pop()
            h=child[c];out.append(d[h]);path+=(c,)
            if p is not None and h in trig and sum(path)%3!=0:d[h],d[p]=d[p],d[h]
            d=d[-S:]+d[:-S];p=h
            assign[k,len(out)-1]=h
        rows[k]=out
    return rows,deck,assign
def encode(base=1,plant=0,cap=100000,limit=40,backend='cadical195',fixed=()):
    S,T=1,0
    trig={T}
    sol=Solver(name=backend);add=sol.add_clause;pool=IDPool()
    def exact(n):
        q=[pool.id()for _ in range(n)]
        add(q)
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
        return q
    root=[exact(83)for _ in range(83)]
    for h in range(83):add([r[h]for r in root])
    data=D
    if plant:
        data,deck,assign=simulate(S,trig,2239+plant,base)
        for i,c in enumerate(deck):add([root[c][i]])
    H=[pool.id()for _ in range(83)]
    add([H[0]])
    for i in range(83):add([-H[i],-H[i-1]])
    for a in fixed:add([H[a]if a>=0 else -H[-a]])
    tree={};events={};pp={};victims={};groups=defaultdict(list)
    for k,r in data.items():
        seen={};seq={};pp[k]=seq
        for t in range(base,min(len(r),limit)):
            path=tuple(r[base:t+1])
            if path not in tree:tree[path]=exact(83)
            for i,z in enumerate(tree[path]):add([-z,H[i]])
            seq[t]=tree[path]
            if seq[t][T] not in events:
                ev=pool.id();events[seq[t][T]]=ev
                add([-ev,seq[t][T]])
                if t==base:add([-ev])
            if plant:add([seq[t][assign[k,t]]])
            c=r[t];i=seen.get(c,base-1);seen[c]=t
            def pathcheck(time,heads,cond):
                start=i+1 if i>=base else base+1
                redirect=defaultdict(list)
                for j in range(start,time):
                    h=(T+(time-j)*S)%83
                    if h in (1,82):continue
                    tag=seq[j][T],c
                    if tag not in victims:
                        v=pool.id();victims[tag]=v
                        add([-v,events[seq[j][T]]]);add([-v,-seq[j-1][T]])
                        groups[seq[j][T]].append(v)
                        pathcheck(j,seq[j-1],[-v])
                    redirect[h].append(victims[tag])
                for h,z in enumerate(heads):
                    q=(h-(time-i)*S)%83
                    clause=cond+[-z]+redirect[h]
                    if i<base:add(clause+[root[c][(q+S)%83]])
                    elif i==base:add(clause+([seq[i][q]]if q<83 else []))
                    else:
                        add(clause+[events[seq[i][T]]]+([seq[i][q]]if q<83 else []))
                        add(clause+[-events[seq[i][T]]]+([seq[i-1][q]]if q<83 else []))
            if t<limit:pathcheck(t,seq[t],[])
    for q in groups.values():
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
    sol.conf_budget(cap);q=sol.solve_limited()
    out=dict(s=S,t=T,base=base,plant=plant,status=str(q),conflicts=sol.accum_stats()['conflicts'])
    if q:
        m=set(sol.get_model())
        out['layout']=[i for i,h in enumerate(H)if h in m]
    out['backend']=backend
    sol.delete();return out
def job(args):return encode(*args)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=6)as ex:
        data=list(ex.map(job,[(b,p)for p in range(1,7)for b in (0,1)]+[(b,0,100000,40,a)for a in ('cadical195','glucose42')for b in (0,1)]))
        f.with_suffix('.json').write_text(json.dumps(data))
        for d in data:print(d['base'],d['plant'],d['status'],d['conflicts'])
