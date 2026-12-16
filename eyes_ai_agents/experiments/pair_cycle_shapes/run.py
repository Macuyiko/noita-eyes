import collections
import functools
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/pair_hole_charts/run.py'
SOURCE=ROOT/'experiments/pivot_inverse_lag/result.json'
spec=importlib.util.spec_from_file_location('pair_shape_helper',HELPER)
H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)


def partitions(n,minimum=1):
    if n==0:
        yield ()
    for k in range(minimum,n+1):
        for tail in partitions(n-k,k):
            yield (k,)+tail


def inventory(vertex_cycles):
    p=[]; offset=0
    for n in vertex_cycles:
        p.extend(offset+(i+1)%n for i in range(n));offset+=n
    edges=list(itertools.combinations(range(13),2)); todo=set(edges); lengths=[]
    while todo:
        first=min(todo); current=first; n=0
        while True:
            todo.remove(current);n+=1
            current=tuple(sorted((p[current[0]],p[current[1]])))
            if current==first:
                break
        lengths.append(n)
    return tuple(sorted(lengths,reverse=True))


def signature(op,aux):
    aux=set(aux); vertices=set(range(83))-aux
    m={x:y for x,y in op.items() if x not in aux}
    assert all(y in vertices for y in m.values())
    incoming=set(m.values()); paths=[]; covered=set(); closed=[]
    for start in sorted(vertices-incoming):
        x=start; length=1;covered.add(x)
        while x in m:
            x=m[x];length+=1;covered.add(x)
        if length>1:
            paths.append(length)
    while vertices-covered:
        start=min(vertices-covered);x=start;length=0
        while x not in covered:
            covered.add(x);length+=1;x=m[x]
        assert x==start
        closed.append(length)
    return tuple(sorted(closed,reverse=True)),tuple(sorted(paths,reverse=True))


@functools.lru_cache(None)
def fits(closed,paths,host):
    counts=collections.Counter(host)
    for c in closed:
        counts[c]-=1
        if counts[c]<0:
            return 'NO',0
    capacities=tuple(sorted(counts.elements(),reverse=True));nodes=0
    class Cap(Exception):
        pass
    @functools.lru_cache(None)
    def place(i,bins):
        nonlocal nodes
        nodes+=1
        if nodes>100000:
            raise Cap()
        if i==len(paths):
            return True
        item=paths[i];previous=None
        for j,c in enumerate(bins):
            if c<item or c==previous:
                continue
            previous=c
            rest=list(bins);rest[j]-=item
            if place(i+1,tuple(sorted((x for x in rest if x),reverse=True))):
                return True
        return False
    try:
        return ('YES' if place(0,capacities) else 'NO'),nodes
    except Cap:
        return 'UNKNOWN',nodes


def evaluate(rows,types):
    ops=H.maps(rows);choices=H.auxiliary_sets(ops);records=[]
    for aux in choices:
        maps=[]
        for op in ops:
            closed,paths=signature(op,aux)
            states=[fits(closed,paths,host)[0] for vertex,host in types]
            maps.append(dict(closed=closed,paths=paths,
                             yes=[i for i,s in enumerate(states) if s=='YES'],
                             unknown=[i for i,s in enumerate(states) if s=='UNKNOWN']))
        status='NO' if any(not m['yes'] and not m['unknown'] for m in maps) else (
            'YES_MARGINAL' if all(m['yes'] for m in maps) else 'UNKNOWN')
        records.append(dict(auxiliary=aux,status=status,maps=maps))
    return records


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n] for n in H.NAMES];assert sum(map(len,rows))==1036
    types=[(v,inventory(v)) for v in partitions(13)];assert len(types)==101
    target=evaluate(rows,types)
    print('target',collections.Counter(r['status'] for r in target),flush=True)
    controls=[]
    for c in json.loads(SOURCE.read_bytes())['controls']:
        source=c['source'];records=evaluate(source['rows'],types)
        truth=next(r for r in records if r['auxiliary']==source['auxiliary'])
        assert truth['status']=='YES_MARGINAL'
        controls.append(dict(seed=source['seed'],source_sha256=source['source_sha256'],records=records))
        print('source',source['seed'],collections.Counter(r['status'] for r in records),flush=True)
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [ROOT/'data/corpus.json',HELPER,SOURCE,HERE/'PLAN.md',Path(__file__)]}
    report=dict(hashes=hashes,types=[dict(vertices=v,pairs=h) for v,h in types],
                target=target,controls=controls,cache=str(fits.cache_info()))
    (HERE/'result.json').write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
