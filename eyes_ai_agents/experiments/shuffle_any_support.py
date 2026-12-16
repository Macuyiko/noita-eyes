from shuffle_rank_groups import *
from itertools import combinations
from ortools.sat.python import cp_model
import time
def constraints(groups):
    index={x:i for i,g in enumerate(groups) for x in g}
    domains=[set(range(83)) for g in groups]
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
def lower(groups):
    possible,index=constraints(groups)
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
        if time.monotonic()-start>7:break
        keep=[x for x in keys if not s.value(b[x])]
        if possible(keep):break
        for a in list(keep):
            test=[x for x in keep if x!=a]
            if not possible(test):keep=test
        assert keep
        clauses.append(keep)
        m.add_bool_or([b[x] for x in keep])
    return dict(bound=best,clauses=clauses)

def profiles():
    pair=[]
    for name,(a,i,b,j,n) in windows.items():
        for t in range(int(name=='W1S'),n):pair.append(((a,i+t),(b,j+t)))
    masks=defaultdict(list)
    for k,row in data.items():
        for i in range(len(row)):
            mask=sum(1<<j for j,edge in enumerate(pair) if (k,i) in edge)
            state=tuple(int(a==k and t>i) for edge in pair for a,t in edge)
            masks[mask].append(((k,i),state))
    out=defaultdict(list)
    for items in masks.values():
        sub=defaultdict(list)
        for site,state in items:sub[site[0],state].append(site)
        for (k,x),(l,y) in combinations(sub,2):
            if k==l:continue
            sig=tuple('E2' if a else 'W4' if b else 'root' for a,b in zip(x,y))
            out[sig].extend((a,b) for a in sub[k,x] for b in sub[l,y])
    return out,pair
if __name__=='__main__':
    out,pair=profiles()
    results=[]
    print(len(out),sum(map(len,out.values())),flush=True)
    for sig,items in out.items():
        eq=[((sig[2*t],data[a][i]),(sig[2*t+1],data[b][j]),j-i) for t,((a,i),(b,j)) in enumerate(pair)]
        try:g=list(groups_for(eq))
        except AssertionError:continue
        if any(len({(k,r) for (k,c),r in group.items()})!=len(group) for group in g):continue
        result=lower(g)
        print(items[0],len(items),result['bound'],flush=True)
        results.append(dict(signature=sig,example=items[0],count=len(items),**result))
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=results,coordinates='raw zero-based header-inclusive common raw0. E2 and W4 denote first and second post-event charts only.',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,path,p,prior,path.with_name('shuffle_rank_groups.py')]}),indent=1))
