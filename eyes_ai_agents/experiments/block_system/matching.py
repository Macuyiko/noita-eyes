import importlib.util
import itertools
import json
import random
import threading
import time
from collections import defaultdict
from pathlib import Path

from ortools.sat.python import cp_model
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose4

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('block_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)

def bundles(maps,total):
    parent={p:p for p in itertools.combinations(range(total),2)}
    def root(p):
        p=tuple(sorted(p))
        while parent[p]!=p:
            parent[p]=parent[parent[p]]
            p=parent[p]
        return p
    for edges in maps:
        for (a,b),(c,d) in itertools.combinations(edges,2):
            x,y=root((a,c)),root((b,d))
            if x!=y:
                parent[y]=x
    groups=defaultdict(list)
    for p in parent:
        groups[root(p)].append(p)
    valid=[]
    rejected=0
    for edges in groups.values():
        vertices=[x for edge in edges for x in edge]
        if len(set(vertices))==len(vertices):
            valid.append(sorted(edges))
        else:
            rejected+=1
    return sorted(valid),rejected

def audit(maps,total,n,large,pairs):
    mate={}
    for a,b in pairs:
        assert a!=b and a not in mate and b not in mate
        mate[a]=b;mate[b]=a
    assert len(mate)==n and set(large)<=set(mate)<=set(range(total))
    for edges in maps:
        for a,b in edges:
            assert (a in mate)==(b in mate)
        for (a,b),(c,d) in itertools.combinations(edges,2):
            assert (mate.get(a)==c)==(mate.get(b)==d)

def solve(maps,total,n,large,method):
    start=time.monotonic()
    groups,rejected=bundles(maps,total)
    incident=[[j for j,g in enumerate(groups) if any(i in edge for edge in g)] for i in range(total)]
    out=dict(n=n,method=method,bundles=len(groups),rejected=rejected)
    if method=='cp':
        model=cp_model.CpModel()
        selected=[model.new_bool_var(f'x{j}') for j in range(len(groups))]
        active=[model.new_bool_var(f'a{i}') for i in range(total)]
        for i in range(total):
            model.add(sum(selected[j] for j in incident[i])==active[i])
        model.add(sum(active)==n)
        for i in large:
            model.add(active[i]==1)
        for edges in maps:
            for a,b in edges:
                model.add(active[a]==active[b])
        solver=cp_model.CpSolver()
        solver.parameters.num_search_workers=1
        solver.parameters.max_time_in_seconds=10
        solver.parameters.random_seed=611
        status=solver.solve(model)
        out['status']=solver.status_name(status)
        out['solver_seconds']=solver.wall_time
        if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
            out['pairs']=[edge for j,g in enumerate(groups) if solver.value(selected[j]) for edge in g]
    else:
        # Independent direct pair variables: no bundle compression is used.
        pool=IDPool()
        x={p:pool.id(('p',p)) for p in itertools.combinations(range(total),2)}
        active=[pool.id(('a',i)) for i in range(total)]
        clauses=[]
        for i in range(total):
            neighbors=[v for p,v in x.items() if i in p]
            clauses+=CardEnc.atmost(neighbors,1,vpool=pool,encoding=EncType.seqcounter).clauses
            clauses.append([-active[i],*neighbors])
            clauses.extend([[-v,active[i]] for v in neighbors])
        clauses+=CardEnc.equals(active,n,vpool=pool,encoding=EncType.seqcounter).clauses
        clauses.extend([[active[i]] for i in large])
        for edges in maps:
            for a,b in edges:
                clauses.extend([[-active[a],active[b]],[active[a],-active[b]]])
            for (a,b),(c,d) in itertools.combinations(edges,2):
                left=x[tuple(sorted((a,c)))];right=x[tuple(sorted((b,d)))]
                clauses.extend([[-left,right],[left,-right]])
        with Glucose4(bootstrap_with=clauses) as solver:
            timer=threading.Timer(10,solver.interrupt)
            timer.start()
            began=time.monotonic()
            try:
                status=solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
            out['solver_seconds']=time.monotonic()-began
            out['status']={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[status]
            if status:
                true={v for v in solver.get_model() if v>0}
                out['pairs']=[p for p,v in x.items() if v in true]
    out['seconds']=time.monotonic()-start
    if 'pairs' in out:
        audit(maps,total,n,large,out['pairs'])
    return out

def brute(maps,total,n,large):
    def generate(rest,pairs):
        if not rest:
            try:
                audit(maps,total,n,large,pairs)
                return True
            except AssertionError:
                return False
        a,*tail=rest
        return any(generate([x for x in tail if x!=b],pairs+[(a,b)]) for b in tail)
    return any(generate(list(included),[]) for included in itertools.combinations(range(total),n)
               if set(large)<=set(included))

def plant(seed,sizes):
    rng=random.Random(seed)
    labels=list(range(83));rng.shuffle(labels)
    maps=[]
    for size in sizes:
        blocks=list(range(40));rng.shuffle(blocks)
        image=[]
        for b in blocks:
            flip=rng.randrange(2)
            image.extend((2*b+flip,2*b+1-flip))
        maps.append([(labels[i],labels[image[i]]) for i in rng.sample(range(80),size)])
    truth=[labels[i:i+2] for i in range(0,80,2)]
    large=core.component(maps,83)
    audit(maps,83,80,large,truth)
    fits=[solve(maps,83,80,large,method) for method in ('cp','sat')]
    return dict(seed=seed,maps=maps,truth=truth,fits=fits)

def main():
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    primary,_=core.maps(rows,False)
    rng=random.Random(611999)
    tiny=[]
    for total,n in ((6,6),(7,6),(8,8),(8,6)):
        for _ in range(8):
            maps=[]
            for _ in range(3):
                perm=list(range(total));rng.shuffle(perm)
                maps.append([(i,perm[i]) for i in rng.sample(range(total),total-2)])
            large=core.component(maps,total)
            expected=brute(maps,total,n,large)
            fits=[solve(maps,total,n,large,method) for method in ('cp','sat')]
            assert fits[0]['status']==('OPTIMAL' if expected else 'INFEASIBLE')
            assert fits[1]['status']==('SAT' if expected else 'UNSAT')
            tiny.append(dict(total=total,n=n,maps=maps,expected=expected,fits=fits))
    positives=[plant(611000+i,[len(m) for m in primary]) for i in range(3)]
    gate=all('pairs' in fit for p in positives for fit in p['fits'])
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in
                       (source,HERE/'run.py',HERE/'MATCH_PLAN.md',Path(__file__))},
                tiny=tiny,positives=positives,gate=gate,results=[])
    def save():
        (HERE/'matching.json').write_text(json.dumps(output,indent=2)+'\n')
    save()
    print('matching gate',gate,[[ (x['status'],round(x['solver_seconds'],3)) for x in p['fits']] for p in positives],flush=True)
    if not gate:
        return
    for full in (False,True):
        maps,coords=core.maps(rows,full)
        large=core.component(maps,83)
        record=dict(full=full,maps=maps,coordinates=coords,large=large,models=[])
        output['results'].append(record)
        for n in range(len(large)+(len(large)%2),83,2):
            fits=[solve(maps,83,n,large,method) for method in ('cp','sat')]
            record['models'].append(dict(n=n,fits=fits))
            save()
            print(full,n,[(x['status'],round(x['solver_seconds'],3)) for x in fits],flush=True)
    output['complete']=True
    save()

if __name__=='__main__':
    main()
