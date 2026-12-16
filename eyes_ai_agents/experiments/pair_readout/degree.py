import importlib.util
import itertools
import json
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('pair_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
spec=importlib.util.spec_from_file_location('pair_graph',HERE/'graph.py')
graph=importlib.util.module_from_spec(spec);spec.loader.exec_module(graph)

def check(maps,total,included,edges,degree,large):
    included=set(included)
    assert set(large)<=included<=set(range(total))
    edges={tuple(sorted(p)) for p in edges}
    assert all(a!=b and a in included and b in included for a,b in edges)
    counts=Counter(v for p in edges for v in p)
    assert all(counts[a]==(degree if a in included else 0) for a in range(total))
    for m in maps:
        for a,b in m:
            assert (a in included)==(b in included)
        for (a,b),(c,d) in itertools.combinations(m,2):
            assert (tuple(sorted((a,c))) in edges)==(tuple(sorted((b,d))) in edges)

def solve(maps,vertices,total,large):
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
    variables={p:model.new_bool_var(f'r{p}') for p in roots}
    adjacent={p:variables[root(p)] for p in pairs}
    active=[model.new_bool_var(f'a{i}') for i in range(total)]
    model.add(sum(active)==vertices*(vertices-1)//2)
    for i in large:
        model.add(active[i]==1)
    for m in maps:
        for a,b in m:
            model.add(active[a]==active[b])
    for (a,b),v in adjacent.items():
        model.add(v<=active[a]);model.add(v<=active[b])
    degree=2*(vertices-2)
    for a in range(total):
        model.add(sum(adjacent[tuple(sorted((a,b)))] for b in range(total) if b!=a)==degree*active[a])
    solver=core.cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=10
    solver.parameters.random_seed=614
    status=solver.solve(model)
    out=dict(status=solver.status_name(status),seconds=solver.wall_time,
             relation_classes=len(roots),conflicts=solver.num_conflicts,branches=solver.num_branches)
    if status in (core.cp_model.FEASIBLE,core.cp_model.OPTIMAL):
        included=[i for i,bit in enumerate(active) if solver.value(bit)]
        edges=[p for p,bit in adjacent.items() if solver.value(bit)]
        check(maps,total,included,edges,degree,large)
        out.update(included=included,relation_edges=edges)
        neighbors={a:{b for pair in edges if a in pair for b in pair if b!=a} for a in included}
        counts=[Counter(),Counter()]
        for a,b in itertools.combinations(included,2):
            counts[b in neighbors[a]][len(neighbors[a]&neighbors[b])]+=1
        out['common_neighbor_histograms']=[sorted(c.items()) for c in counts]
        out['card_graph']=False
        if vertices>=5:
            try:
                recovered,_=graph.recover(neighbors,vertices)
                perms=[graph.relative(recovered,[(a,b) for a,b in m if a in recovered],vertices) for m in maps]
                out.update(card_graph=True,recovered_edges=sorted(recovered.items()),permutations=perms)
            except AssertionError:
                pass
    return out

def brute(maps,total,large):
    def matchings(items):
        if not items:
            yield []
        else:
            a=items[0]
            for j in range(1,len(items)):
                for rest in matchings(items[1:j]+items[j+1:]):
                    yield [(a,items[j])]+rest
    for included in itertools.combinations(range(total),6):
        if not set(large)<=set(included):
            continue
        for absent in matchings(list(included)):
            edges=set(itertools.combinations(included,2))-set(absent)
            try:
                check(maps,total,included,edges,4,large)
                return True
            except AssertionError:
                pass
    return False

def main():
    rng=random.Random(614999)
    tiny=[]
    for total in (6,7):
        for _ in range(16):
            maps=[]
            for _ in range(3):
                p=list(range(total));rng.shuffle(p)
                maps.append([(i,p[i]) for i in rng.sample(range(total),4)])
            large=core.coords.component(maps,total)
            expected=brute(maps,total,large)
            fit=solve(maps,4,total,large)
            assert fit['status']==('OPTIMAL' if expected else 'INFEASIBLE')
            tiny.append(dict(total=total,maps=maps,large=large,expected=expected,fit=fit))
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    primary,_=core.coords.maps(rows,False)
    core.solve=solve
    plants=[]
    for i in range(3):
        p=core.plant(614000+i,[len(m) for m in primary]);plants.append(p)
        print('degree plant',i,p['fit']['status'],round(p['fit']['seconds'],3),flush=True)
        if 'included' not in p['fit']:
            break
    gate=len(plants)==3 and all('included' in p['fit'] for p in plants)
    results=[]
    if gate:
        for full in (False,True):
            maps,coords=core.coords.maps(rows,full)
            large=core.coords.component(maps,83)
            fit=solve(maps,13,83,large)
            results.append(dict(full=full,maps=maps,coordinates=coords,large=large,fit=fit))
            print('actual',full,fit['status'],round(fit['seconds'],3),fit.get('card_graph'),flush=True)
    paths=[source,HERE/'run.py',core.COORD,HERE/'graph.py',HERE/'DEGREE_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
                tiny=tiny,plants=plants,gate=gate,results=results)
    (HERE/'degree.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
