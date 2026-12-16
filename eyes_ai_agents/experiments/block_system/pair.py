import importlib.util
import itertools
import json
import random
import threading
import time
from pathlib import Path

from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose4

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('block_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)

def formula(maps,total,n,d,large):
    pairs=list(itertools.combinations(range(total),2))
    parent={p:p for p in pairs}
    def root(p):
        p=tuple(sorted(p))
        while parent[p]!=p:
            parent[p]=parent[parent[p]]
            p=parent[p]
        return p
    def merge(a,b):
        a,b=root(a),root(b)
        if a!=b:
            parent[b]=a
    for edges in maps:
        for (a,b),(c,e) in itertools.combinations(edges,2):
            merge((a,c),(b,e))
    pool=IDPool()
    active=[pool.id(('a',i)) for i in range(total)]
    pair={p:pool.id(('p',root(p))) for p in pairs}
    def lit(a,b):
        return pair[tuple(sorted((a,b)))]
    clauses=set()
    def add(c):
        s=set(c)
        if any(-x in s for x in s):
            return
        clauses.add(tuple(sorted(s)))
    def card(lits,bound,kind,guard=None):
        cnf=kind(lits=lits,bound=bound,vpool=pool,encoding=EncType.seqcounter)
        for c in cnf.clauses:
            add(c+([-guard] if guard is not None else []))
    for i in large:
        add([active[i]])
    card(active,n,CardEnc.equals)
    for edges in maps:
        for a,b in edges:
            add([-active[a],active[b]])
            add([active[a],-active[b]])
    for (a,b),v in pair.items():
        add([-v,active[a]])
        add([-v,active[b]])
    for a,b,c in itertools.combinations(range(total),3):
        x,y,z=lit(a,b),lit(a,c),lit(b,c)
        add([-x,-y,z]); add([-x,-z,y]); add([-y,-z,x])
    for a in range(total):
        neighbors=[lit(a,b) for b in range(total) if b!=a]
        card(neighbors,d-1,CardEnc.atmost)
        card(neighbors,d-1,CardEnc.atleast,active[a])
    return sorted(clauses),active,pair,pool.top

def solve(maps,total,n,k,d,large):
    start=time.monotonic()
    clauses,active,pair,variables=formula(maps,total,n,d,large)
    build=time.monotonic()-start
    with Glucose4(bootstrap_with=clauses) as solver:
        timer=threading.Timer(10,solver.interrupt)
        timer.start()
        try:
            status=solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        out=dict(n=n,k=k,d=d,status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[status],
                 build_seconds=build,seconds=time.monotonic()-start-build,
                 variables=variables,clauses=len(clauses),stats=solver.accum_stats())
        if status:
            true={x for x in solver.get_model() if x>0}
            remaining={i for i,v in enumerate(active) if v in true}
            groups=[]
            while remaining:
                a=min(remaining)
                group={a}|{b for b in remaining if b!=a and pair[tuple(sorted((a,b)))] in true}
                assert len(group)==d
                groups.append(sorted(group))
                remaining-=group
            assert len(groups)==k
            out['groups']=groups
            audit_partition(maps,total,large,out)
    return out

def audit_partition(maps,total,large,out):
    groups=[set(g) for g in out['groups']]
    included=set().union(*groups)
    assert len(groups)==out['k'] and all(len(g)==out['d'] for g in groups)
    assert sum(map(len,groups))==len(included)==out['n']
    assert set(large)<=included<=set(range(total))
    labels={a:i for i,g in enumerate(groups) for a in g}
    for edges in maps:
        for a,b in edges:
            assert (a in included)==(b in included)
        relevant=[(a,b) for a,b in edges if a in included]
        for (a,b),(c,d) in itertools.combinations(relevant,2):
            assert (labels[a]==labels[c])==(labels[b]==labels[d])

def brute(maps,total,n,k,d,large):
    for included in itertools.combinations(range(total),n):
        if not set(large)<=set(included):
            continue
        def partitions(rest,groups):
            if not rest:
                out=dict(n=n,k=k,d=d,groups=groups)
                try:
                    audit_partition(maps,total,large,out)
                    return True
                except AssertionError:
                    return False
            first,*tail=rest
            for others in itertools.combinations(tail,d-1):
                group=[first,*others]
                if partitions([x for x in tail if x not in others],groups+[group]):
                    return True
            return False
        if partitions(list(included),[]):
            return True
    return False

def main():
    old=json.loads((HERE/'result.json').read_bytes())
    rng=random.Random(610777)
    tiny=[]
    for total,n,k,d in ((6,6,2,3),(6,6,3,2),(7,6,3,2),(8,8,4,2)):
        for _ in range(8):
            maps=[]
            for _ in range(3):
                perm=list(range(total));rng.shuffle(perm)
                maps.append([(i,perm[i]) for i in rng.sample(range(total),total-2)])
            large=core.component(maps,total)
            expected=brute(maps,total,n,k,d,large)
            fit=solve(maps,total,n,k,d,large)
            assert fit['status']==('SAT' if expected else 'UNSAT')
            tiny.append(dict(total=total,n=n,k=k,d=d,maps=maps,fit=fit))
    positives=[solve(p['maps'],83,80,10,8,core.component(p['maps'],83)) for p in old['positives']]
    negative=solve([[(i,(i+1)%7) for i in range(7)]],8,8,4,2,list(range(7)))
    gate=all(p['status']=='SAT' for p in positives) and negative['status']=='UNSAT'
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in
                       (core.ROOT/'data/corpus.json',HERE/'run.py',HERE/'PLAN.md',
                        HERE/'result.json',HERE/'PAIR_PLAN.md',Path(__file__))},
                tiny=tiny,positives=positives,negative=negative,gate=gate,results=[])
    def save():
        (HERE/'pair.json').write_text(json.dumps(output,indent=2)+'\n')
    save()
    print('pair gate',gate,[(p['status'],round(p['seconds'],2)) for p in positives],flush=True)
    if not gate:
        return
    rows=json.loads((core.ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    for full in (False,True):
        maps,coords=core.maps(rows,full)
        large=core.component(maps,83)
        record=dict(full=full,maps=maps,coordinates=coords,large=large,models=[])
        output['results'].append(record)
        for n in range(len(large),84):
            for k in range(2,n):
                if n%k:
                    continue
                fit=solve(maps,83,n,k,n//k,large)
                record['models'].append(fit)
                save()
                print(full,n,k,n//k,fit['status'],round(fit['seconds'],2),flush=True)
    output['complete']=True
    save()

if __name__=='__main__':
    main()
