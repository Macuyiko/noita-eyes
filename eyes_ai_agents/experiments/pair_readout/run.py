import importlib.util
import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COORD=ROOT/'experiments/block_system/run.py'
spec=importlib.util.spec_from_file_location('block_coords',COORD)
coords=importlib.util.module_from_spec(spec);spec.loader.exec_module(coords)

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def audit(maps,vertices,total,out):
    edges=out['edges']
    included={i for i,e in enumerate(edges) if e is not None}
    assert len(included)==vertices*(vertices-1)//2
    assert {tuple(edges[i]) for i in included}==set(itertools.combinations(range(vertices),2))
    assert len(edges)==total
    for m,perm in zip(maps,out['permutations'],strict=True):
        assert sorted(perm)==list(range(vertices))
        for a,b in m:
            assert (a in included)==(b in included)
            if a in included:
                assert sorted(perm[x] for x in edges[a])==edges[b]

def solve(maps,vertices,total,large):
    n=vertices
    model=cp_model.CpModel()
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
    model.add(u[large[0]]==0);model.add(v[large[0]]==1)
    permutations=[]
    for j,m in enumerate(maps):
        p=[model.new_int_var(0,n-1,f'p{j}_{k}') for k in range(n)]
        model.add_all_different(p)
        permutations.append(p)
        for t,(a,b) in enumerate(m):
            x=model.new_int_var(0,n,f'x{j}_{t}')
            y=model.new_int_var(0,n,f'y{j}_{t}')
            model.add_element(u[a],p+[n],x)
            model.add_element(v[a],p+[n],y)
            model.add_min_equality(u[b],[x,y])
            model.add_max_equality(v[b],[x,y])
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=10
    solver.parameters.random_seed=612
    status=solver.solve(model)
    out=dict(status=solver.status_name(status),seconds=solver.wall_time,
             conflicts=solver.num_conflicts,branches=solver.num_branches)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        out['edges']=[[solver.value(a),solver.value(b)] if solver.value(bit) else None
                      for a,b,bit in zip(u,v,active,strict=True)]
        out['permutations']=[[solver.value(x) for x in p] for p in permutations]
        audit(maps,n,total,out)
    return out

def brute(maps):
    pairs=list(itertools.combinations(range(4),2))
    for edges in itertools.permutations(pairs):
        if edges[0]!=(0,1):
            continue
        if all(any(all(tuple(sorted((p[edges[a][0]],p[edges[a][1]])))==edges[b]
                           for a,b in m) for p in itertools.permutations(range(4))) for m in maps):
            return True
    return False

def plant(seed,sizes):
    rng=random.Random(seed)
    labels=list(range(83));rng.shuffle(labels)
    pairs=list(itertools.combinations(range(13),2))
    index={p:i for i,p in enumerate(pairs)}
    maps=[];permutations=[]
    for size in sizes:
        perm=list(range(13));rng.shuffle(perm)
        permutations.append(perm)
        maps.append([(labels[i],labels[index[tuple(sorted(perm[x] for x in pairs[i]))]])
                     for i in rng.sample(range(78),size)])
    edges=[None]*83
    for i,p in enumerate(pairs):
        edges[labels[i]]=list(p)
    truth=dict(edges=edges,permutations=permutations)
    audit(maps,13,83,truth)
    large=coords.component(maps,83)
    assert len(large)<=78
    fit=solve(maps,13,83,large)
    return dict(seed=seed,maps=maps,truth=truth,large=large,fit=fit)

def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rng=random.Random(612999)
    tiny=[]
    for _ in range(12):
        maps=[]
        for _ in range(3):
            p=list(range(6));rng.shuffle(p)
            maps.append([(i,p[i]) for i in rng.sample(range(6),4)])
        expected=brute(maps)
        fit=solve(maps,4,6,list(range(6)))
        assert fit['status']==('OPTIMAL' if expected else 'INFEASIBLE')
        tiny.append(dict(maps=maps,expected=expected,fit=fit))
    primary,_=coords.maps(rows,False)
    positives=[]
    for i in range(3):
        p=plant(612000+i,[len(m) for m in primary])
        positives.append(p)
        print('plant',i,p['fit']['status'],round(p['fit']['seconds'],2),flush=True)
        if 'edges' not in p['fit']:
            break
    gate=len(positives)==3 and all('edges' in p['fit'] for p in positives)
    results=[]
    if gate:
        for full in (False,True):
            maps,positions=coords.maps(rows,full)
            large=coords.component(maps,83)
            fit=solve(maps,13,83,large)
            results.append(dict(full=full,maps=maps,coordinates=positions,large=large,fit=fit))
            print('actual',full,fit['status'],round(fit['seconds'],2),flush=True)
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in (source,COORD,HERE/'PLAN.md',Path(__file__))},
                tiny=tiny,positives=positives,gate=gate,results=results)
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
