from branch_pair import *
from pysat.solvers import Cadical195
from pysat.formula import IDPool
from pysat.card import CardEnc
U=Path(__file__)
def solve(path,cap=100000):
    s=Cadical195();f=IDPool()
    def one(a):
        s.add_clause(a)
        if len(a)>1:s.append_formula(CardEnc.atmost(a,1,vpool=f).clauses)
    def perm(mask):
        r=[{j:f.id()for j,y in enumerate(row)if y}for row in mask]
        for x in r:one(list(x.values()))
        for j in range(83):one([d[j]for d in r if j in d])
        return r
    X,Y=[perm(p)for p in parents]
    B=[perm([[1]*83]*83)for _ in range(4)]
    trig=collections.defaultdict(list)
    for i,(k,t,l) in enumerate(events[1:]):
        p=[X,Y][int(k=='E2')]
        a=at(list(range(83)),t);b=B[path.index(i)//2]
        for j,g in p[D[l][t]].items():trig[a[j]].append(g)
        for c,row in enumerate(p):
            valid=[j for j,y in enumerate(allowed[i][c])if y]
            if len(valid)==83:continue
            for j,g in row.items():
                s.add_clause([-g]+[b[a[j]][q] for q in valid])
    for h in trig:one(trig[h])
    # The first branch must lead to Y exactly.
    a=at(list(range(83)),3);d=at(list(range(83)),4)
    for c,row in enumerate(X):
        for j,g in row.items():
            b=B[0][a[j]]
            s.add_clause([-g]+[b[d[q]]for q in Y[c]])
            for q,v in Y[c].items():
                s.add_clause([-g,-v,b[d[q]]])
                s.add_clause([-g,-b[d[q]],v])
    s.conf_budget(cap)
    r=s.solve_limited();stats=s.accum_stats()
    print(path,r,stats,flush=True)
    res=dict(path=path,status=r,stats=stats)
    if r:
        m=set(s.get_model())
        def read(x):return [next(j for j,g in row.items()if g in m)for row in x]
        charts=[read(X),read(Y)]
        moves=[read(z) for z in B]
        for i in range(1,8):
            b=moves[path.index(i)//2]
            postloc=[b[j] for j in before(i,charts)]
            v=at(list(range(83)),events[i+1][1]+1)
            charts.append([v.index(x)for x in postloc])
        o=decode([A,H]+charts,D);replay(o,D)
        assert [transform(i,charts)for i in path]==[p for p in moves for _ in range(2)]
        res.update(fit=o,charts=charts)
    s.delete()
    return res
if __name__=='__main__':
    out=solve([0,5,1,4,6,3,7,2])
    U.with_suffix('.json').write_text(json.dumps(out))
