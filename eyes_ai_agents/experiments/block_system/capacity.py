import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('block_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)

def bound_dsu(maps,a,b,total=83):
    parent=list(range(total))
    size=[1]*total
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    def union(x,y):
        x,y=root(x),root(y)
        if x==y:
            return False
        if size[x]<size[y]:
            x,y=y,x
        parent[y]=x
        size[x]+=size[y]
        return True
    union(a,b)
    operations=[op for m in maps for op in (m,[(y,x) for x,y in m])]
    while True:
        changed=False
        for op in operations:
            representatives={}
            for x,y in op:
                r=root(x)
                if r in representatives:
                    changed|=union(y,representatives[r])
                else:
                    representatives[r]=y
        if not changed:
            return max(size)

def clique(large,bounds,d):
    edges={(a,b) for a,b,v in bounds if v>d}
    neighbors={a:{b for b in large if b!=a and tuple(sorted((a,b))) in edges} for a in large}
    order=sorted(large,key=lambda a:(-len(neighbors[a]),a))
    rng=random.Random(610991)
    best=[]
    for attempt in range(257):
        if attempt:
            rng.shuffle(order)
        chosen=[]
        for a in order:
            if all(a in neighbors[b] for b in chosen):
                chosen.append(a)
        if len(chosen)>len(best):
            best=chosen[:]
    return best

def compute(maps):
    large=core.component(maps,83)
    bounds=core.bounds(maps,83)
    records=[]
    cache={}
    for n in range(len(large),84):
        for k in range(2,n):
            if n%k:
                continue
            d=n//k
            if d not in cache:
                cache[d]=clique(large,bounds,d)
            chosen=cache[d]
            excluded=len(chosen)>k
            record=dict(n=n,k=k,d=d,clique=chosen,status='EXCLUDED' if excluded else 'UNRESOLVED')
            if excluded:
                certificate=[]
                for a,b in itertools.combinations(chosen[:k+1],2):
                    capacity=bound_dsu(maps,a,b)
                    assert capacity>d
                    certificate.append((a,b,capacity))
                record['certificate']=certificate
            records.append(record)
    return dict(large=large,bounds=bounds,models=records)

def main():
    old=json.loads((HERE/'result.json').read_bytes())
    plants=[]
    for p in old['positives']:
        computed=compute(p['maps'])
        truth=p['witness']['colors']
        for a,b,bound in computed['bounds']:
            if truth[a]==truth[b] and truth[a]<10:
                assert bound<=8
        specific=next(r for r in computed['models'] if (r['n'],r['k'],r['d'])==(80,10,8))
        assert specific['status']=='UNRESOLVED'
        plants.append(dict(seed=p['seed'],result=computed))
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    results=[]
    for full in (False,True):
        maps,coords=core.maps(rows,full)
        computed=compute(maps)
        results.append(dict(full=full,maps=maps,coordinates=coords,**computed))
        print('full',full,'component',len(computed['large']),
              'excluded',sum(r['status']=='EXCLUDED' for r in computed['models']),
              'total',len(computed['models']),flush=True)
        print([(r['n'],r['k'],r['d'],len(r['clique']),r['status']) for r in computed['models']],flush=True)
    paths=[source,HERE/'run.py',HERE/'PLAN.md',HERE/'result.json',HERE/'pair.py',HERE/'pair.json',
           HERE/'PAIR_PLAN.md',HERE/'CAPACITY_PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
             plants=plants,results=results,independent_certificate_replay=True)
    (HERE/'capacity.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
