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
    tree={};assign={};rows={}
    for k,r in D.items():
        d=deck[:];out=r[:base];p=None;path=()
        for c in r[base:]:
            if path not in tree:tree[path]=rng.sample(range(S),S),{}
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
def encode(S,T,base=1,plant=False,cap=25000,limit=40):
    trig={T}
    sol=Solver(name='glucose42');add=sol.add_clause;pool=IDPool()
    def exact(n):
        q=[pool.id()for _ in range(n)]
        add(q)
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
        return q
    root=[exact(83)for _ in range(83)]
    for h in range(83):add([r[h]for r in root])
    data=D
    if plant:
        data,deck,assign=simulate(S,trig,2238+S*83+T,base)
        for i,c in enumerate(deck):add([root[c][i]])
    tree={};events={};pp={};victims={};groups=defaultdict(list)
    for k,r in data.items():
        seen={};seq={};pp[k]=seq
        for t in range(base,min(len(r),limit)):
            path=tuple(r[base:t+1])
            if path not in tree:tree[path]=exact(S)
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
                    if h>=S:continue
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
                    elif i==base:add(clause+([seq[i][q]]if q<S else []))
                    else:
                        add(clause+[events[seq[i][T]]]+([seq[i][q]]if q<S else []))
                        add(clause+[-events[seq[i][T]]]+([seq[i-1][q]]if q<S else []))
            if t<limit:pathcheck(t,seq[t],[])
    for q in groups.values():
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
    sol.conf_budget(cap);q=sol.solve_limited()
    out=dict(s=S,t=T,base=base,plant=plant,status=str(q),conflicts=sol.accum_stats()['conflicts'])
    sol.delete();return out
def job(args):return encode(*args)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=8)as ex:
        for b in [1,0]:
            args=[(s,t,b,True)for s in range(28,42)for t in (0,s//2,s-1)]+[(s,t,b,False)for s in range(28,42)for t in range(s)]
            data=[]
            with f.with_name('lag_maybe_'+str(b)+'.jsonl').open('w')as stream:
                for q in ex.map(job,args):
                    data.append(q)
                    print(json.dumps(q),file=stream,flush=True)
            print(b,Counter((q['plant'],q['s'],q['status']) for q in data),flush=True)
