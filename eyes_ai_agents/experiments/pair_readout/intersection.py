import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('pair_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def solve(maps,vertices,total,large):
    n=vertices
    model=core.cp_model.CpModel()
    active=[model.new_bool_var(f'a{i}') for i in range(total)]
    u=[model.new_int_var(0,n,f'u{i}') for i in range(total)]
    v=[model.new_int_var(0,n,f'v{i}') for i in range(total)]
    codes=[model.new_int_var(0,(n+1)**2+total,f'c{i}') for i in range(total)]
    for i in range(total):
        model.add(u[i]<v[i]).only_enforce_if(active[i])
        model.add(v[i]<n).only_enforce_if(active[i])
        model.add(u[i]==n).only_enforce_if(active[i].Not())
        model.add(v[i]==n).only_enforce_if(active[i].Not())
        model.add(codes[i]==(n+1)*u[i]+v[i]).only_enforce_if(active[i])
        model.add(codes[i]==(n+1)**2+i).only_enforce_if(active[i].Not())
    model.add_all_different(codes)
    model.add(sum(active)==n*(n-1)//2)
    for i in large:
        model.add(active[i]==1)
    order=large+[i for i in range(total) if i not in large]
    previous=model.new_constant(-1)
    for i in order:
        for endpoint in (u[i],v[i]):
            model.add(endpoint<=previous+1).only_enforce_if(active[i])
            normalized=model.new_int_var(0,n-1,f'norm{i}_{endpoint.index}')
            model.add(normalized==endpoint).only_enforce_if(active[i])
            model.add(normalized==0).only_enforce_if(active[i].Not())
            nxt=model.new_int_var(0,n-1,f'max{i}_{endpoint.index}')
            model.add_max_equality(nxt,[previous,normalized])
            previous=nxt
    # Redundant shared-card relation and exact line-graph degrees.
    import itertools
    pairkeys=list(itertools.combinations(range(total),2))
    parent={p:p for p in pairkeys}
    def root(p):
        p=tuple(sorted(p))
        while parent[p]!=p:
            parent[p]=parent[parent[p]]
            p=parent[p]
        return p
    for m in maps:
        for (a,b),(c,d) in itertools.combinations(m,2):
            left,right=root((a,c)),root((b,d))
            if left!=right:
                parent[right]=left
    roots={root(p) for p in pairkeys}
    relations={p:model.new_bool_var(f'rel{p}') for p in sorted(roots)}
    adjacent={p:relations[root(p)] for p in pairkeys}
    for a,b in pairkeys:
        relation=adjacent[a,b]
        eq=[]
        for j,(left,right) in enumerate(((u[a],u[b]),(u[a],v[b]),(v[a],u[b]),(v[a],v[b]))):
            bit=model.new_bool_var(f'eq{a}_{b}_{j}')
            model.add(left==right).only_enforce_if(bit)
            model.add(left!=right).only_enforce_if(bit.Not())
            eq.append(bit)
            model.add_bool_or([relation,active[a].Not(),active[b].Not(),bit.Not()])
        model.add_bool_or(eq).only_enforce_if(relation)
        model.add(active[a]==1).only_enforce_if(relation)
        model.add(active[b]==1).only_enforce_if(relation)
    for a in range(total):
        neighbors=[adjacent[tuple(sorted((a,b)))] for b in range(total) if a!=b]
        model.add(sum(neighbors)==2*(n-2)*active[a])
    permutations=[]
    for j,m in enumerate(maps):
        p=[model.new_int_var(0,n-1,f'p{j}_{k}') for k in range(n)]
        model.add_all_different(p);permutations.append(p)
        for t,(a,b) in enumerate(m):
            x=model.new_int_var(0,n,f'x{j}_{t}')
            y=model.new_int_var(0,n,f'y{j}_{t}')
            model.add_element(u[a],p+[n],x)
            model.add_element(v[a],p+[n],y)
            model.add_min_equality(u[b],[x,y])
            model.add_max_equality(v[b],[x,y])
    solver=core.cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=60
    solver.parameters.random_seed=613
    status=solver.solve(model)
    out=dict(status=solver.status_name(status),seconds=solver.wall_time,
             conflicts=solver.num_conflicts,branches=solver.num_branches)
    if status in (core.cp_model.OPTIMAL,core.cp_model.FEASIBLE):
        out['edges']=[[solver.value(a),solver.value(b)] if solver.value(bit) else None
                      for a,b,bit in zip(u,v,active,strict=True)]
        out['permutations']=[[solver.value(x) for x in p] for p in permutations]
        core.audit(maps,n,total,out)
    return out

def main():
    original=json.loads((HERE/'result.json').read_bytes())
    tiny=[]
    for r in original['tiny']:
        fit=solve(r['maps'],4,6,list(range(6)))
        assert fit['status']==('OPTIMAL' if r['expected'] else 'INFEASIBLE')
        tiny.append(dict(maps=r['maps'],expected=r['expected'],fit=fit))
    # Use the original independently generated physical plant builder,
    # substituting this equivalent solver before generating fresh keys.
    core.solve=solve
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    primary,_=core.coords.maps(rows,False)
    positives=[]
    for i in range(3):
        p=core.plant(613000+i,[len(m) for m in primary]);positives.append(p)
        print('intersection plant',i,p['fit']['status'],round(p['fit']['seconds'],2),flush=True)
        if 'edges' not in p['fit']:
            break
    gate=len(positives)==3 and all('edges' in p['fit'] for p in positives)
    results=[]
    if gate:
        for full in (False,True):
            maps,coords=core.coords.maps(rows,full)
            large=core.coords.component(maps,83)
            fit=solve(maps,13,83,large)
            results.append(dict(full=full,maps=maps,coordinates=coords,large=large,fit=fit))
            print('actual',full,fit['status'],round(fit['seconds'],2),flush=True)
    paths=[source,HERE/'run.py',HERE/'PLAN.md',HERE/'result.json',HERE/'canonical.py',HERE/'INTERSECTION_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
                tiny=tiny,positives=positives,gate=gate,results=results)
    (HERE/'intersection.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
