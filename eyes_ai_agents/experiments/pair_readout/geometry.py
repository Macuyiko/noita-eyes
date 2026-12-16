import importlib.util
import itertools
import json
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('degree_core',HERE/'degree.py')
degree=importlib.util.module_from_spec(spec);spec.loader.exec_module(degree)
core=degree.core

def embedding(maps,included,edges,n,total):
    neighbors={a:{b for e in edges if a in e for b in e if b!=a} for a in included}
    if n>=5:
        try:
            recovered,_=degree.graph.recover(neighbors,n)
            perms=[degree.graph.relative(recovered,[(a,b) for a,b in m if a in recovered],n) for m in maps]
        except AssertionError:
            return None
    else:
        universe=list(itertools.combinations(range(n),2))
        wanted={tuple(p) for p in edges}
        recovered=None
        for assignment in itertools.permutations(universe):
            trial=dict(zip(included,assignment))
            if any((bool(set(trial[a])&set(trial[b])))!=((a,b) in wanted)
                   for a,b in itertools.combinations(included,2)):
                continue
            try:
                perms=[degree.graph.relative(trial,[(a,b) for a,b in m if a in trial],n) for m in maps]
                recovered=trial
                break
            except AssertionError:
                pass
        if recovered is None:
            return None
    out=dict(edges=[list(recovered[i]) if i in recovered else None for i in range(total)],permutations=perms)
    core.audit(maps,n,total,out)
    return out

def solve(maps,vertices,total,large):
    started=time.monotonic()
    pairs=list(itertools.combinations(range(total),2))
    parent={p:p for p in pairs}
    def root(p):
        p=tuple(sorted(p))
        while parent[p]!=p:
            parent[p]=parent[parent[p]]
            p=parent[p]
        return p
    for m in maps:
        for (a,b),(c,d) in itertools.combinations(m,2):
            x,y=root((a,c)),root((b,d))
            if x!=y:
                parent[y]=x
    model=core.cp_model.CpModel()
    roots=sorted({root(p) for p in pairs})
    relations={p:model.new_bool_var(f'r{p}') for p in roots}
    adjacent={p:relations[root(p)] for p in pairs}
    active=[model.new_bool_var(f'a{i}') for i in range(total)]
    model.add(sum(active)==vertices*(vertices-1)//2)
    for i in large:
        model.add(active[i]==1)
    for m in maps:
        for a,b in m:
            model.add(active[a]==active[b])
    for (a,b),v in adjacent.items():
        model.add(v<=active[a]);model.add(v<=active[b])
    for a in range(total):
        model.add(sum(adjacent[tuple(sorted((a,b)))] for b in range(total) if b!=a)==2*(vertices-2)*active[a])
    products={}
    def product(x,y):
        if x.index==y.index:
            return x
        key=tuple(sorted((x.index,y.index)))
        if key not in products:
            bit=model.new_bool_var(f'and{key}')
            model.add(bit<=x);model.add(bit<=y);model.add(bit>=x+y-1)
            products[key]=bit
        return products[key]
    constrained=set()
    trace=[]
    out=dict(status='UNKNOWN',trace=trace)
    for iteration in range(32):
        remaining=120-(time.monotonic()-started)
        if remaining<=0:
            break
        solver=core.cp_model.CpSolver()
        solver.parameters.num_search_workers=1
        solver.parameters.max_time_in_seconds=remaining
        solver.parameters.random_seed=615
        status=solver.solve(model)
        item=dict(iteration=iteration,status=solver.status_name(status),seconds=solver.wall_time,
                  conflicts=solver.num_conflicts,branches=solver.num_branches,
                  constraints_before=len(constrained))
        trace.append(item)
        if status==core.cp_model.INFEASIBLE:
            out['status']='INFEASIBLE'
            break
        if status not in (core.cp_model.OPTIMAL,core.cp_model.FEASIBLE):
            break
        included=[i for i,bit in enumerate(active) if solver.value(bit)]
        edges=[p for p,bit in adjacent.items() if solver.value(bit)]
        degree.check(maps,total,included,edges,2*(vertices-2),large)
        item.update(included=included,relation_edges=edges)
        neighbors={a:{b for e in edges if a in e for b in e if b!=a} for a in included}
        violations=[]
        for a,b in itertools.combinations(included,2):
            expected=vertices-2 if b in neighbors[a] else 4
            actual=len(neighbors[a]&neighbors[b])
            if expected!=actual:
                violations.append((abs(expected-actual),a,b,actual,expected))
        item['violations']=len(violations)
        if not violations:
            candidate=embedding(maps,included,edges,vertices,total)
            if candidate is not None:
                out.update(candidate,status='COMPATIBLE')
                break
            # Exclude precisely this invalid graph/inclusion assignment.
            bits=[*relations.values(),*active]
            model.add_bool_or([bit.Not() if solver.value(bit) else bit for bit in bits])
            item['no_good']=True
            continue
        chosen=sorted(violations,key=lambda t:(-t[0],t[1],t[2]))[:128]
        item['added_pairs']=[]
        for _,a,b,_,_ in chosen:
            assert (a,b) not in constrained
            constrained.add((a,b));item['added_pairs'].append((a,b))
            common=[product(adjacent[tuple(sorted((a,c)))],adjacent[tuple(sorted((b,c)))])
                    for c in range(total) if c!=a and c!=b]
            both=product(active[a],active[b])
            model.add(sum(common)==4*both+(vertices-6)*adjacent[a,b])
        if total>10:
            print('candidate',iteration,'violations',len(violations),'cuts',len(constrained),
                  'elapsed',round(time.monotonic()-started,2),flush=True)
    out.update(seconds=time.monotonic()-started,common_pair_constraints=len(constrained),
               relation_classes=len(roots),product_variables=len(products))
    return out

def main():
    old=json.loads((HERE/'result.json').read_bytes())
    tiny=[]
    for t in old['tiny']:
        fit=solve(t['maps'],4,6,list(range(6)))
        assert fit['status']==('COMPATIBLE' if t['expected'] else 'INFEASIBLE')
        tiny.append(dict(maps=t['maps'],expected=t['expected'],fit=fit))
    core.solve=solve
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    primary,_=core.coords.maps(rows,False)
    plants=[]
    for i in range(3):
        p=core.plant(615000+i,[len(m) for m in primary]);plants.append(p)
        print('geometry plant',i,p['fit']['status'],round(p['fit']['seconds'],2),flush=True)
        if 'edges' not in p['fit']:
            break
    gate=len(plants)==3 and all('edges' in p['fit'] for p in plants)
    results=[]
    if gate:
        for full in (False,True):
            maps,coords=core.coords.maps(rows,full)
            large=core.coords.component(maps,83)
            fit=solve(maps,13,83,large)
            results.append(dict(full=full,maps=maps,coordinates=coords,large=large,fit=fit))
            print('actual',full,fit['status'],round(fit['seconds'],2),flush=True)
    paths=[source,HERE/'run.py',core.COORD,HERE/'degree.py',HERE/'graph.py',HERE/'GEOMETRY_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
                tiny=tiny,plants=plants,gate=gate,results=results)
    (HERE/'geometry.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
