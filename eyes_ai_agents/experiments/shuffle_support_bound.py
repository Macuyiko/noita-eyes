from shuffle_rank_groups import *
from itertools import combinations
from ortools.sat.python import cp_model
def constraints():
    groups=list(groups_for(equations(data)))
    index={x:i for i,g in enumerate(groups) for x in g}
    forbid=defaultdict(set)
    for k,row in data.items():
        for i,c in enumerate(row):
            if i!=where.get(k):forbid[frame(k,i),c].add(i%83)
    domains=[]
    for g in groups:
        d=[v for v in range(83) if all((t+v)%83 not in forbid[x] and (x!=('zero',0) or (t+v)%83==0) for x,t in g.items())]
        assert d
        domains.append(set(d))
    def possible(links):
        adj=defaultdict(list)
        for k,c in links:
            l,r=('root',c),(k,c)
            a,b=index[l],index[r];delta=groups[a][l]-groups[b][r]
            adj[a].append((b,delta));adj[b].append((a,-delta))
        seen=set()
        for u in adj:
            if u in seen:continue
            q=[u];pos={u:0};domain=set(domains[u]);used=set()
            for a in q:
                for (k,c),t in groups[a].items():
                    x=k,(pos[a]+t)%83
                    if x in used:return False
                    used.add(x)
                for b,d in adj[a]:
                    v=(pos[a]+d)%83
                    if b in pos:
                        if v!=pos[b]:return False
                    else:
                        q.append(b);pos[b]=v
                        domain={t for t in domain if (t+v)%83 in domains[b]}
                        if not domain:return False
            seen.update(q)
        return True
    return possible,index
def lower():
    possible,index=constraints()
    keys=[(k,c) for k in where for c in range(83)]
    single=[(a,) for a in keys if not possible([a])]
    rest=[a for a in keys if (a,) not in single]
    def vertices(x):return {index['root',x[1]],index[x]}
    pairs=[p for p in combinations(rest,2) if vertices(p[0])&vertices(p[1]) and not possible(p)]
    print(len(single),len(pairs),flush=True)
    clauses=single+pairs
    m=cp_model.CpModel()
    b={x:m.new_bool_var(str(x)) for x in keys}
    z=m.new_int_var(0,83,'z')
    for k in where:m.add(sum(b[k,c] for c in range(83))==z)
    for cl in clauses:m.add_bool_or([b[x] for x in cl])
    m.minimize(z)
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=8
    s.parameters.max_time_in_seconds=1
    best=0
    start=time.monotonic()
    for _ in range(1200):
        status=s.solve(m)
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
        if s.best_objective_bound>best:
            best=s.best_objective_bound
            print('bound',best,len(clauses),flush=True)
        if time.monotonic()-start>40:break
        keep=[x for x in keys if not s.value(b[x])]
        if possible(keep):break
        for a in list(keep):
            test=[x for x in keep if x!=a]
            if not possible(test):keep=test
        assert keep
        clauses.append(keep)
        m.add_bool_or([b[x] for x in keep])
    return dict(bound=best,clauses=clauses)
if __name__=='__main__':
    import time
    x=lower()
    path=Path(__file__)
    x.update(coordinates='raw zero-based header-inclusive common raw0',where=where,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,path,p,prior,path.with_name('shuffle_rank_groups.py')]})
    path.with_suffix('.json').write_text(json.dumps(x,indent=1))
