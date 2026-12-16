import itertools
import json
import random
from collections import Counter
from hashlib import sha256
from pathlib import Path

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=(("E2",39,"E2",74,32),("E4",57,"E5",58,33),
         ("E4",68,"W4",71,34),("E1",33,"W1",33,17))
COPIES=(("E2",45),("E2",80),("W1",40),("W1",70))

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def maps(rows,full):
    result=[]
    coords=[]
    def add(left,right):
        pairs=[(rows[a][i],rows[b][j]) for (a,i),(b,j) in zip(left,right,strict=True)]
        m=dict(pairs)
        assert all(m[a]==b for a,b in pairs) and len(set(m.values()))==len(m)
        result.append(list(m.items()))
        coords.append([left,right])
    for a,s,b,t,n in WINDOWS:
        add([(a,s+i) for i in range(1,n)],[(b,t+i) for i in range(1,n)])
    if full:
        def positions(j,offsets):
            p,s=COPIES[j]
            return [(p,s+i+2*(j>=2 and i>=12)) for i in offsets]
        add(positions(0,range(24)),positions(1,range(24)))
        for block in (range(11),range(12,24)):
            for j in range(1,4):
                add(positions(0,block),positions(j,block))
    return result,coords

def component(maps,n):
    groups=[{i} for i in range(n)]
    for edges in maps:
        for a,b in edges:
            left=next(g for g in groups if a in g)
            right=next(g for g in groups if b in g)
            if left is not right:
                left.update(right)
                groups.remove(right)
    return sorted(max(groups,key=len))

def bounds(maps,n):
    ops=[dict(op) for m in maps for op in (m,[(b,a) for a,b in m])]
    result=[]
    for a,b in itertools.combinations(range(n),2):
        groups=[{a,b}]
        while True:
            changed=False
            for op in ops:
                for g in groups[:]:
                    image={op[x] for x in g if x in op}
                    if len(image)<2 or any(image<=s for s in groups):
                        continue
                    touched=[s for s in groups if s & image]
                    groups=[s for s in groups if not s & image]
                    groups.append(image.union(*touched))
                    changed=True
            if not changed:
                break
        result.append((a,b,max(map(len,groups))))
    return result

def solve(maps,total,orbit,k,d,large,pair_bounds):
    model=cp_model.CpModel()
    color=[model.new_int_var(0,k,f'c{i}') for i in range(total)]
    active=[]
    for i,c in enumerate(color):
        bit=model.new_bool_var(f'a{i}')
        model.add(c<k).only_enforce_if(bit)
        model.add(c==k).only_enforce_if(bit.Not())
        active.append(bit)
    for i in large:
        model.add(active[i]==1)
    for v,capacity in [(j,d) for j in range(k)]+[(k,total-orbit)]:
        bits=[]
        for i,c in enumerate(color):
            bit=model.new_bool_var(f'b{i}_{v}')
            model.add(c==v).only_enforce_if(bit)
            model.add(c!=v).only_enforce_if(bit.Not())
            bits.append(bit)
        model.add(sum(bits)==capacity)
    order=large+[i for i in range(total) if i not in large]
    model.add(color[order[0]]==0)
    last=model.new_constant(0)
    for t,i in enumerate(order[1:],1):
        model.add(color[i]<=last+1).only_enforce_if(active[i])
        normalized=model.new_int_var(0,k-1,f'norm{t}')
        model.add(normalized==color[i]).only_enforce_if(active[i])
        model.add(normalized==0).only_enforce_if(active[i].Not())
        nxt=model.new_int_var(0,k-1,f'max{t}')
        model.add_max_equality(nxt,[last,normalized])
        last=nxt
    for a,b,size in pair_bounds:
        if size>d:
            model.add(color[a]!=color[b]).only_enforce_if([active[a],active[b]])
    permutations=[]
    for j,edges in enumerate(maps):
        perm=[model.new_int_var(0,k-1,f'p{j}_{i}') for i in range(k)]
        model.add_all_different(perm)
        for a,b in edges:
            model.add_element(color[a],perm+[k],color[b])
        permutations.append(perm)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=10
    solver.parameters.random_seed=610
    status=solver.solve(model)
    out=dict(n=orbit,k=k,d=d,status=solver.status_name(status),seconds=solver.wall_time,
             conflicts=solver.num_conflicts,branches=solver.num_branches)
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        out['colors']=[solver.value(c) for c in color]
        out['permutations']=[[solver.value(x) for x in p] for p in permutations]
        replay(maps,total,large,out)
    return out

def replay(maps,total,large,out):
    k,d=out['k'],out['d']
    colors=out['colors']
    assert len(colors)==total and all(0<=x<=k for x in colors)
    assert all(colors[i]<k for i in large)
    assert Counter(colors)==Counter({**{i:d for i in range(k)},**({k:total-out['n']} if total>out['n'] else {})})
    for edges,perm in zip(maps,out['permutations'],strict=True):
        assert sorted(perm)==list(range(k))
        assert all((perm+[k])[colors[a]]==colors[b] for a,b in edges)

def plant(seed,sizes):
    rng=random.Random(seed)
    labels=list(range(83))
    rng.shuffle(labels)
    inverse={label:i for i,label in enumerate(labels)}
    result=[]
    perms=[]
    for size in sizes:
        block=list(range(10))
        rng.shuffle(block)
        images=[]
        for i in range(10):
            within=list(range(8))
            rng.shuffle(within)
            images.extend(8*block[i]+v for v in within)
        edges=[(labels[i],labels[images[i]]) for i in rng.sample(range(80),size)]
        result.append(edges)
        perms.append(block)
    witness=dict(n=80,k=10,d=8,colors=[inverse[i]//8 if inverse[i]<80 else 10 for i in range(83)],permutations=perms)
    replay(result,83,component(result,83),witness)
    fit=solve(result,83,80,10,8,component(result,83),bounds(result,83))
    return dict(seed=seed,maps=result,witness=witness,fit=fit)

def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    primary,_=maps(rows,False)
    positives=[plant(610000+i,[len(m) for m in primary]) for i in range(3)]
    negative_maps=[[(i,(i+1)%7) for i in range(7)]]
    negative=solve(negative_maps,8,8,4,2,list(range(7)),bounds(negative_maps,8))
    gate=all(p['fit']['status'] in ('OPTIMAL','FEASIBLE') for p in positives) and negative['status']=='INFEASIBLE'
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in (source,Path(__file__),HERE/'PLAN.md')},
                positives=positives,negative=negative,gate=gate,results=[])
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n')
    print('gate',gate,[(p['fit']['status'],round(p['fit']['seconds'],2)) for p in positives],flush=True)
    if not gate:
        return
    for full in (False,True):
        edges,coords=maps(rows,full)
        large=component(edges,83)
        pair_bounds=bounds(edges,83)
        record=dict(full=full,maps=edges,coordinates=coords,large=large,bounds=pair_bounds,models=[])
        output['results'].append(record)
        for n in range(len(large),84):
            for k in range(2,n):
                if n%k:
                    continue
                fit=solve(edges,83,n,k,n//k,large,pair_bounds)
                record['models'].append(fit)
                (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n')
                print(full,n,k,n//k,fit['status'],round(fit['seconds'],2),flush=True)
    output['complete']=True
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
