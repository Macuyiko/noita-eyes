import importlib.util
import itertools
import json
import random
import threading
from pathlib import Path

from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose4

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('match_core',HERE/'matching.py')
matching=importlib.util.module_from_spec(spec)
spec.loader.exec_module(matching)

def disjoint(maps,n,total,large,banned):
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
    for pair in banned:
        clauses.append([-x[tuple(sorted(pair))]])
    for edges in maps:
        for a,b in edges:
            clauses.extend([[-active[a],active[b]],[active[a],-active[b]]])
        for (a,b),(c,d) in itertools.combinations(edges,2):
            left=x[tuple(sorted((a,c)))];right=x[tuple(sorted((b,d)))]
            clauses.extend([[-left,right],[left,-right]])
    with Glucose4(bootstrap_with=clauses) as solver:
        timer=threading.Timer(10,solver.interrupt);timer.start()
        try:
            status=solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        out=dict(status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[status])
        if status:
            true={v for v in solver.get_model() if v>0}
            pairs=[p for p,v in x.items() if v in true]
            matching.audit(maps,total,n,large,pairs)
            assert not set(map(tuple,map(sorted,pairs))) & set(map(tuple,map(sorted,banned)))
            out['pairs']=pairs
    return out

def complete(maps,pairs,n,seed):
    rng=random.Random(seed)
    blocks=[sorted(p) for p in pairs]
    index={x:i for i,b in enumerate(blocks) for x in b}
    included=set(index)
    outside=sorted(set(range(83))-included)
    def connected(perms):
        reached={min(included)}
        while True:
            nxt=reached|{p[x] for p in perms for x in reached}
            if nxt==reached:
                return reached==included
            reached=nxt
    for attempt in range(256):
        perms=[]
        for edges in maps:
            raw=dict(edges)
            blockmap={index[a]:index[b] for a,b in edges if a in included}
            assert len(set(blockmap.values()))==len(blockmap)
            left=sorted(set(range(len(blocks)))-set(blockmap))
            right=sorted(set(range(len(blocks)))-set(blockmap.values()))
            rng.shuffle(right)
            blockmap.update(zip(left,right))
            perm=[-1]*83
            for b,source in enumerate(blocks):
                target=blocks[blockmap[b]]
                fixed={a:raw[a] for a in source if a in raw}
                freeleft=[a for a in source if a not in fixed]
                freeright=[v for v in target if v not in fixed.values()]
                rng.shuffle(freeright)
                fixed.update(zip(freeleft,freeright))
                for a,v in fixed.items():
                    perm[a]=v
            fixed={a:raw[a] for a in outside if a in raw}
            left=[a for a in outside if a not in fixed]
            right=[a for a in outside if a not in fixed.values()]
            rng.shuffle(right);fixed.update(zip(left,right))
            for a,b in fixed.items():
                perm[a]=b
            assert sorted(perm)==list(range(83))
            assert all(perm[a]==b for a,b in edges)
            assert all(set(perm[a] for a in b) in [set(c) for c in blocks] for b in blocks)
            perms.append(perm)
        if connected(perms):
            # A separately formed undirected graph also checks the orbit.
            graph={x:set() for x in included}
            for perm in perms:
                for x in included:
                    graph[x].add(perm[x]);graph[perm[x]].add(x)
            todo=[min(included)];seen=set(todo)
            while todo:
                x=todo.pop()
                new=graph[x]-seen;seen.update(new);todo.extend(new)
            assert seen==included and len(seen)==n
            return dict(status='TRANSITIVE',attempt=attempt,permutations=perms)
    return dict(status='UNRESOLVED',attempts=256)

def main():
    source=HERE/'matching.json'
    record=json.loads(source.read_bytes())
    assert record['complete'] and record['gate']
    plants=[]
    for p in record['positives']:
        fit=p['fits'][0]
        large=matching.core.component(p['maps'],83)
        alt=disjoint(p['maps'],80,83,large,fit['pairs'])
        plants.append(dict(seed=p['seed'],alternative=alt))
    results=[]
    for r in record['results']:
        for m in r['models']:
            first=m['fits'][0]['pairs']
            alt=disjoint(r['maps'],m['n'],83,r['large'],first)
            completions=[complete(r['maps'],first,m['n'],611900+m['n'])]
            if 'pairs' in alt:
                completions.append(complete(r['maps'],alt['pairs'],m['n'],611990+m['n']))
            results.append(dict(full=r['full'],n=m['n'],alternative=alt,completions=completions))
            print(r['full'],m['n'],alt['status'],[x['status'] for x in completions],flush=True)
    paths=[source,HERE/'matching.py',HERE/'ALTERNATIVE_PLAN.md',Path(__file__),matching.core.ROOT/'data/corpus.json']
    out=dict(hashes={str(p.relative_to(matching.core.ROOT)):matching.core.digest(p) for p in paths},plants=plants,results=results)
    (HERE/'alternatives.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
