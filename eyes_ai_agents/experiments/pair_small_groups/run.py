import gzip
import hashlib
import itertools
import json
import re
from collections import Counter,deque
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),
         ('E4',68,'W4',71,34),('E1',33,'W1',33,17)]
PAIRS=list(itertools.combinations(range(13),2));PAIR_INDEX={pair:i for i,pair in enumerate(PAIRS)}
ORDERS=[13,26,39,52,78,156,5616,3113510400,6227020800]


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def catalog():
    source=(HERE/'catalog.grp').read_text(encoding='utf-8')
    block=source.split('TRANSGRP[13]:=')[1].split('TRANSPROPERTIES[13]')[0]
    result=[];last=0
    for match in re.finditer(r'"([^"]+)"',block):
        text=re.sub(r'\s+','',block[last:match.start()]);generators=[]
        for expression in re.findall(r'(?:\(\d+(?:,\d+)*\))+',text):
            p=list(range(13))
            for cycle in re.findall(r'\(([^)]+)\)',expression):
                points=[int(x)-1 for x in cycle.split(',')]
                assert len(set(points))==len(points) and all(0<=x<13 for x in points)
                for a,b in zip(points,points[1:]+points[:1]):
                    p[a]=b
            assert sorted(p)==list(range(13));generators.append(p)
        result.append(dict(id=f'13T{len(result)+1}',name=match.group(1),generators=generators,
                           expected_order=ORDERS[len(result)]))
        last=match.end()
    assert len(result)==9
    return result


def closure(generators):
    identity=tuple(range(13));known={identity};pending=deque([identity])
    while pending:
        p=pending.popleft()
        for g in generators:
            q=tuple(g[p[i]] for i in range(13))
            if q not in known:
                known.add(q);pending.append(q)
                assert len(known)<=10000
    return sorted(known)


def cycle_type(p):
    seen=set();lengths=[]
    for i in range(13):
        if i in seen:
            continue
        j=i;length=0
        while j not in seen:
            seen.add(j);length+=1;j=p[j]
        lengths.append(length)
    return tuple(sorted(lengths))


def stats(permutations):
    maximum=-1;witness=None;inventory=Counter()
    for p in permutations:
        types=cycle_type(p);inventory[types]+=1
        action=[PAIR_INDEX[tuple(sorted((p[a],p[b])))] for a,b in PAIRS]
        noninvolutive=any(action[action[i]]!=i for i in range(78))
        fixed=sum(action[i]==i for i in range(78))
        if noninvolutive and fixed>maximum:
            maximum=fixed;witness=list(p)
    return dict(max_noninvolutive_fixed_pairs=maximum,witness=witness,
                cycle_inventory=[dict(type=list(t),count=n) for t,n in sorted(inventory.items())])


def partitions(n,maximum=None):
    if n==0:
        yield []
    else:
        for a in range(min(n,maximum or n),1-1,-1):
            for rest in partitions(n-a,a):
                yield [a]+rest


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    maps=[]
    for a,s,b,t,n in WINDOWS:
        edges=list(zip(full[a][s+1:s+n],full[b][t+1:t+n]));m=dict(edges)
        assert all(m[x]==y for x,y in edges) and len(set(m.values()))==len(m)
        maps.append(m)
    graph={x:set() for x in range(83)}
    for m in maps:
        for a,b in m.items():
            graph[a].add(b);graph[b].add(a)
    core={13};pending=[13]
    while pending:
        x=pending.pop()
        for y in graph[x]-core:
            core.add(y);pending.append(y)
    fixed=[x for x,y in maps[3].items() if x==y and x in core]
    assert len(core)==68 and len(fixed)==8 and maps[3][51]==26 and maps[3][26]==20
    types=catalog();groups=[];results=[]
    for entry in types[:7]:
        permutations=closure(entry['generators']);assert len(permutations)==entry['expected_order']
        result=stats(permutations)
        assert result['max_noninvolutive_fixed_pairs']<8
        groups.append(dict(id=entry['id'],permutations=permutations))
        results.append(dict(**entry,actual_order=len(permutations),group_sha256=objhash(permutations),**result))
        print(entry['id'],len(permutations),result['max_noninvolutive_fixed_pairs'],flush=True)
    bounds=[]
    for parts in partitions(13):
        if len(parts)==1:
            continue
        bound=max([a*(a-1)//2 for a in parts]+[a*b for a,b in itertools.combinations(parts,2)])
        bounds.append(dict(vertex_orbit_sizes=parts,pair_orbit_bound=bound))
    assert len(bounds)==100 and max(x['pair_orbit_bound'] for x in bounds)==66
    p=list(range(13));p[:3]=[1,2,0]
    boundary=stats([p]);assert boundary['max_noninvolutive_fixed_pairs']==45
    pair_chain=[PAIR_INDEX[tuple(sorted(pair))] for pair in ((0,3),(1,3),(2,3))]
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'catalog.grp',HERE/'catalog_page.html',
           HERE/'catalog_binding.json',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; trimmed offsets1..n',
             full_corpus_symbols=1036,windows=WINDOWS,maps=maps,core=sorted(core),fixed=sorted(fixed),
             chain=[51,26,20],catalog=types,small_groups=results,intransitive_bounds=bounds,
             boundary=dict(permutation=p,stats=boundary,pair_chain=pair_chain),
             classification_is_external_premise=True)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    (HERE/'groups.json.gz').write_bytes(gzip.compress(json.dumps(groups,separators=(',',':')).encode(),mtime=0))


if __name__=='__main__':
    main()
