import itertools
import json
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def main():
    source=ROOT/'data/corpus.json';scan=HERE/'result.json'
    rows=json.loads(source.read_bytes())['full'];record=json.loads(scan.read_bytes())
    assert sum(map(len,rows.values()))==1036
    results=[]
    for fit in record['results']:
        edges=[tuple(p) for p in fit['allowed']];start=fit['start']
        neighbors={i:set() for i in range(83)}
        for a,b in edges:
            neighbors[a].add(b);neighbors[b].add(a)
        assert not any(c in neighbors[a] and c in neighbors[b] for a,b in edges for c in range(83))
        components=[];unseen=set(range(83))
        while unseen:
            todo=[min(unseen)];seen=set(todo)
            while todo:
                new=neighbors[todo.pop()]-seen;seen.update(new);todo.extend(new)
            components.append(sorted(seen));unseen-=seen
        bound=sum(len(c)//2 for c in components)
        best=[]
        for mask in range(1<<len(edges)):
            selected=[p for i,p in enumerate(edges) if mask>>i&1]
            values=[x for p in selected for x in p]
            if len(set(values))==len(values) and len(selected)>len(best):
                best=selected
        assert len(best)==bound
        used={x for p in best for x in p}
        pools=sorted([list(p) for p in best]+[[i] for i in range(83) if i not in used])
        assert len(pools)==83-bound
        poolof={x:j for j,p in enumerate(pools) for x in p}
        phases={};inputs={}
        for name,row in rows.items():
            phase={j:next((p.index(x) for x in row[start:] if x in p),0) for j,p in enumerate(pools)}
            phases[name]=[phase[j] for j in range(len(pools))]
            recovered=[];encoded=[]
            for eye in row[start:]:
                j=poolof[eye];recovered.append(j)
                encoded.append(pools[j][phase[j]])
                phase[j]=(phase[j]+1)%len(pools[j])
            assert encoded==row[start:]
            inputs[name]=recovered
        results.append(dict(start=start,triangle_free=True,components=components,
                            maximum_matching=best,matching_upper_bound=bound,
                            minimum_pools=len(pools),pools=pools,phases=phases,inputs=inputs))
        print('start',start,'maximum matching',bound,'minimum pools',len(pools),flush=True)
    paths=[source,scan,HERE/'POOL_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},results=results)
    (HERE/'pools.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
