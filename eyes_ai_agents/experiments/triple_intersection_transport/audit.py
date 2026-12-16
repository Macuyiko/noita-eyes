"""Independent graph-components and set-DP audit; no producer imports."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def transport(rows):
    paths={}
    for name,row in rows.items():
        board=[-1]+list(range(83)); blank=0; path=[]
        for c in row:
            target=board.index(c); path.append((blank,target))
            board[blank],board[target]=board[target],board[blank]; blank=target
        paths[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        m={}
        for k in range(e-s):
            for x,y in zip(paths[a][s+k],paths[b][t+k]):
                assert x not in m or m[x]==y
                m[x]=y
        assert len(set(m.values()))==len(m); maps.append(m)
    return maps


def row_filter(row,domains,caps):
    def extend(states,w,values):
        out=set()
        for a,b in states:
            for v in values:
                x,y=a+(w if v==0 else 0),b+(w if v==2 else 0)
                if x<=caps[0] and y<=caps[2]: out.add((x,y))
        return out
    prefix=[{(0,0)}]
    for c,w in row: prefix.append(extend(prefix[-1],w,domains[c]))
    if (caps[0],caps[2]) not in prefix[-1]: return None
    suffix=[set() for _ in range(len(row)+1)]; suffix[-1]={(0,0)}
    for j in reversed(range(len(row))):
        c,w=row[j]; suffix[j]=extend(suffix[j+1],w,domains[c])
    supported={}
    for j,(c,w) in enumerate(row):
        supported[c]=[]
        for v in domains[c]:
            da=w if v==0 else 0; db=w if v==2 else 0
            if any((caps[0]-a-da,caps[2]-b-db) in suffix[j+1] for a,b in prefix[j]): supported[c].append(v)
    return supported


def check(maps,result,chart=None):
    maps=[{int(k):v for k,v in m.items()} for m in maps]; n=result['n']; total=math.comb(n,3)
    pairs=list(itertools.combinations(range(total),2)); graph={p:set() for p in pairs}
    for m in maps:
        assert len(set(m.values()))==len(m)
        for x,y in itertools.combinations(sorted(m),2):
            p=(x,y); q=tuple(sorted((m[x],m[y]))); graph[p].add(q); graph[q].add(p)
    groups=[]; unseen=set(pairs)
    while unseen:
        start=min(unseen); reached={start}; todo=[start]
        while todo:
            for q in graph[todo.pop()]:
                if q not in reached: reached.add(q); todo.append(q)
        unseen.difference_update(reached); groups.append([list(p) for p in sorted(reached)])
    assert groups==result['classes']
    rows=[Counter() for _ in range(total)]
    for c,group in enumerate(groups):
        for x,y in group: rows[x][c]+=1; rows[y][c]+=1
    caps=[sum(len(set(t)&{0,1,2})==j for t in itertools.combinations(range(n),3)) for j in range(3)]
    assert caps==result['capacities'] and sum(caps)==total-1
    domains=[[v for v in range(3) if caps[v]] for _ in groups]
    failed=False
    for step in result['trace']:
        filtered=row_filter(sorted(rows[step['vertex']].items()),domains,caps)
        if 'contradiction' in step:
            assert filtered is None; failed=True
        else:
            c=step['class']; assert step['before']==domains[c] and filtered[c]==step['after']
            domains[c]=step['after']
    assert domains==result['domains']
    if result['status']=='COUNT_CONTRADICTION': assert failed
    elif result['status']=='LOCAL_COUNTS_SURVIVE':
        assert not failed
        for row in rows:
            filtered=row_filter(sorted(row.items()),domains,caps)
            assert filtered is not None and all(filtered[c]==domains[c] for c in row)
    else: assert result['status']=='UNKNOWN_BUDGET'
    assert Counter(map(len,groups))==Counter({int(k):v for k,v in result['class_size_histogram'].items()})
    assert max(max(row.get(c,0) for row in rows) for c in range(len(groups)))==result['maximum_class_degree']
    if chart is not None:
        domain=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
        assert sorted(chart)==sorted(domain) and result['status']=='LOCAL_COUNTS_SURVIVE'
        for group,allowed in zip(groups,domains):
            values={(chart[x]&chart[y]).bit_count() for x,y in group}
            assert len(values)==1 and next(iter(values)) in allowed


def cycle_signature(p):
    seen=set(); lengths=[]; marked=None
    for start in range(len(p)):
        if start in seen: continue
        cycle=[]; x=start
        while x not in seen: cycle.append(x); seen.add(x); x=p[x]
        assert x==start; lengths.append(len(cycle))
        if 0 in cycle: marked=len(cycle)
    return sorted(lengths),marked


def main():
    result=json.loads((HERE/'result.json').read_text()); assert result['complete']
    for path,digest in result['hashes'].items(): assert sha(ROOT/path)==digest
    triples=list(itertools.combinations(range(5),3)); valid=set()
    for p in itertools.permutations(range(5)):
        action=[triples.index(tuple(sorted(p[c] for c in t))) for t in triples]
        valid.add(json.dumps(cycle_signature(action)))
    small=json.loads((HERE/'small.json').read_text()); small_counts=Counter()
    for c in small:
        expected=json.dumps(cycle_signature(c['permutation'])) in valid
        assert expected==c['has_complete_chart']; check([dict(enumerate(c['permutation']))],c['result'])
        assert not expected or c['result']['status']=='LOCAL_COUNTS_SURVIVE'
        small_counts[str((expected,c['result']['status']))]+=1
    fixtures=json.loads((HERE/'fixtures.json').read_text()); assert len(fixtures)==16
    for f in fixtures:
        for m,p in zip(f['maps'],f['actions']):
            assert sorted(p)==list(range(9))
            for x,y in m.items():
                assert sum(1<<p[c] for c in range(9) if f['chart'][int(x)]>>c&1)==f['chart'][y]
        check(f['maps'],f['result'],f['chart'])
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']; assert sum(map(len,corpus.values()))==1036
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text())
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)]
    for phase in result['phases']:
        name=phase['name']; rows=corpus if name=='actual' else sources[int(name[-1])]['panels']
        maps=transport(rows); assert maps==[{int(k):v for k,v in m.items()} for m in phase['maps']]
        chart=None
        if name!='actual':
            source=sources[int(name[-1])]; chart=[7]+[masks[source['initial_board'].index(c)] for c in range(83)]
        check(maps,phase['result'],chart)
    check(result['negative']['maps'],result['negative']['result'])
    # An84-cycle is impossible for a permutation of nine cards (maximum order20).
    assert result['negative']['result']['status']=='LOCAL_COUNTS_SURVIVE'
    out={'status':'PASS','small_counts':dict(small_counts),'geometric_positive_fixtures':16,
         'full_source_positives':2,'actual_fixed_intersections':result['phases'][0]['result']['fixed_classes'],
         'negative_survives':True,'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__': main()
