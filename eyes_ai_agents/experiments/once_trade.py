from once_rank import *
from pysat.formula import WCNF,IDPool
from pysat.examples.rc2 import RC2
from pysat.card import CardEnc
B=Path(__file__)
def options(data):
    for c in range(83):
        groups={k:{i%83 for i,v in enumerate(r) if v==c} for k,r in data.items() if c in r}
        best={}
        for n in range(len(groups)+1):
            for lost in itertools.combinations(groups,n):
                occ=set().union(*(s for k,s in groups.items() if k not in lost))
                pairs={t for t in occ if (t+1)%83 in occ}
                if len(pairs)>1:continue
                if not pairs:
                    best[None,()]=lost;break
                t=next(iter(pairs))
                offsets=tuple(sorted((t-j)%83 for j in occ))
                best.setdefault((t,offsets),lost)
            else:continue
            break
        yield best
def fit(data):
    pool=IDPool();v=lambda *x:pool.id(x)
    w=WCNF();add=w.append
    choices={};lock=defaultdict(list)
    for c,opts in enumerate(options(data)):
        row=[];base=len(opts[None,()])
        if not base:continue
        for (t,offsets),lost in opts.items():
            if t is None or len(lost)>=base:continue
            z=v('use',c,t,offsets);row.append(z);lock[t].append(z)
            choices[z]=(c,t,offsets,lost)
            for x in offsets:add([-z,v('read',x)])
            add([z],weight=base-len(lost))
        if row:w.extend(CardEnc.atmost(row,1,vpool=pool).clauses)
    for row in lock.values():w.extend(CardEnc.atmost(row,1,vpool=pool).clauses)
    for x in range(1,83):add([-v('read',x),-v('read',x-1)])
    with RC2(w,solver='g4',adapt=True) as rc:
        model=set(rc.compute())
    pick={c:(t,offsets,lost) for z,(c,t,offsets,lost) in choices.items() if z in model}
    return pick
if __name__=='__main__':
    p=fit(D)
    base=sum(len(g[None,()]) for g in options(D))
    cost=sum(len(p[c][2] if c in p else g[None,()]) for c,g in enumerate(options(D)))
    print(base,cost,len(p),flush=True)

