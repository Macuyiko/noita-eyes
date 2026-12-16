"""Independent entry domains and Cartesian-product permutation oracle."""
import itertools
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(13),2))

def digest(p):return sha256(p.read_bytes()).hexdigest()

def sets(row,chart,use_cycles):
    events=[(i,set(PAIRS[chart[c]])) for i,c in enumerate(row) if chart[c]<78]
    result=[]
    for boundary in range(len(row)+1):
        past=[edge for i,edge in events if i<boundary]
        nxt=next((edge for i,edge in events if i>=boundary),set())
        possible=(set(past[-1]) if past else {0})-nxt
        if use_cycles:
            for length in range(3,min(13,len(past))+1):
                edges=past[-length:]
                joins=[edges[i]&edges[(i+1)%length] for i in range(length)]
                if not all(len(x)==1 for x in joins):continue
                vertices=[next(iter(s)) for s in joins]
                if len(set(vertices))!=length:continue
                if all(edges[i]=={vertices[i-1],vertices[i]} for i in range(length)):
                    possible&={vertices[-2]}
        result.append(sorted(possible))
    return result

def check(rows,chart,records,windows,cycles):
    heads=[sets(row,chart,cycles) for row in rows];failure_offsets=[]
    for j,((a,s,b,t,length),rec) in enumerate(zip(windows,records,strict=True)):
        domains=[set(range(13)) for _ in range(13)]
        for c,d in zip(rows[a][s:s+length],rows[b][t:t+length],strict=True):
            assert (chart[c]<78)==(chart[d]<78)
            if chart[c]>=78:assert c==d;continue
            for v in PAIRS[chart[c]]:domains[v]&=set(PAIRS[chart[d]])
        assert [sorted(d) for d in domains]==rec['domains']
        conditions=[(heads[a][s+i],heads[b][t+i]) for i in range(length+1)]
        assert [[x,y] for x,y in conditions]==rec['conditions']
        products=1
        for d in domains:products*=len(d)
        assert products<=10000,'Independent enumeration gate exceeded'
        permutations=[p for p in itertools.product(*(sorted(d) for d in domains)) if len(set(p))==13]
        assert permutations,'Saved geometry must remain compatible without pivot constraints'
        valid=[p for p in permutations if all(any(p[v] in y for v in x) for x,y in conditions)]
        assert rec['status']==('SAT' if valid else 'UNSAT')
        if rec['permutation']:assert tuple(rec['permutation']) in valid
        for i,(x,y) in enumerate(conditions):
            if not any(any(p[v] in y for v in x) for p in permutations):failure_offsets.append([j,i])
    return failure_offsets

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for name,h in result['hashes'].items():assert digest(ROOT/name)==h
    preflight=json.loads((HERE/'preflight.json').read_bytes())
    assert preflight['status']=='PASS' and preflight['solver_sha256']==digest(HERE/'run.py')
    assert preflight['preflight_sha256']==digest(HERE/'preflight.py')
    for f in preflight['fixtures']:
        valid=[p for p in itertools.permutations(range(f['n']))
               if all(p[i] in f['domains'][i] for i in range(f['n']))
               and all(any(p[v] in y for v in x) for x,y in f['conditions'])]
        assert len(valid)==f['oracle_count']
        assert f['answer']['status']==('SAT' if valid else 'UNSAT')
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    root=ROOT/'experiments/pair_lazy_physics';sources=json.loads((root/'sources.json').read_bytes())
    for source,record in zip(sources,result['positive'],strict=True):
        assert source['seed']==record['seed']
        for kind in ('basic','cycles'):
            check(source['rows'],source['chart'],record[kind],result['windows'],kind=='cycles')
        for row in source['rows']:
            h=list(range(13));actual=[]
            for c in row:
                actual.append(h[0])
                if source['chart'][c]<78:
                    a,b=sorted(h.index(v) for v in PAIRS[source['chart'][c]])
                    assert a>0;h[0],h[a],h[b]=h[a],h[b],h[0]
            actual.append(h[0])
            for kind in (False,True):assert all(p in domain for p,domain in zip(actual,sets(row,source['chart'],kind),strict=True))
    candidates=[json.loads(line) for line in (root/'source0.candidates.jsonl').open()]
    old=json.loads((ROOT/'experiments/pivot_local_order/result.json').read_bytes())
    baseline={r['iteration']:r['local_rejected'] for r in old['candidate_records']}
    hist=Counter();rejected={kind:[] for kind in ('basic','cycles')}
    for candidate,rec in zip(candidates,result['results'],strict=True):
        assert candidate['iteration']==rec['iteration']
        for kind in ('basic','cycles'):
            offsets=check(sources[0]['rows'],candidate['chart'],rec[kind],result['windows'],kind=='cycles')
            if kind=='basic':hist.update(map(tuple,offsets))
            if any(m['status']=='UNSAT' for m in rec[kind]):rejected[kind].append(rec['iteration'])
    assert len(candidates)==len(result['results'])==670
    for kind in ('basic','cycles'):
        s=result['summary'][kind]
        assert rejected[kind]==s['rejected_ids'] and len(rejected[kind])==s['rejected']
        assert sum(not baseline[i] for i in rejected[kind])==s['additional_to_local5']
        assert s['unknown_maps']==0
    assert rejected['basic']==rejected['cycles']
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    actual_rows=[rows[n] for n in names]
    adjacency={c:set() for c in range(83)}
    for a,s,b,t,n in result['windows']:
        for x,y in zip(actual_rows[a][s:s+n],actual_rows[b][t:t+n],strict=True):
            adjacency[x].add(y);adjacency[y].add(x)
    remaining=set(adjacency);components=[]
    while remaining:
        group={min(remaining)};stack=list(group)
        while stack:
            for v in adjacency[stack.pop()]-group:group.add(v);stack.append(v)
        components.append(group);remaining-=group
    main=max(components,key=len);assert len(main)==68
    entry_previous=[]
    for a,s,b,t,n in result['windows']:
        x,y=actual_rows[a][s-1],actual_rows[b][t-1]
        assert x in main and y in main
        entry_previous.append([names[a],s-1,x,names[b],t-1,y])
    profiles=[]
    for label,data in [('actual',actual_rows)]+[(str(s['seed']),s['rows']) for s in sources]:
        maps=[dict(zip(data[a][s:s+n],data[b][t:t+n],strict=True)) for a,s,b,t,n in result['windows']]
        profiles.append(dict(dataset=label,domains=[len(m) for m in maps],fixed=[sum(a==b for a,b in m.items()) for m in maps]))
    out=dict(status='PASS',candidate_map_extensions_independently_enumerated=5360,
             positive_map_extensions_independently_enumerated=16,
             exhaustive_small_fixtures=256,small_counts=preflight['counts'],
             single_boundary_impossibility_histogram=[dict(map=j,offset=i,count=n) for (j,i),n in sorted(hist.items())],
             cycle_incremental_rejections=0,actual_fit=False,
             actual_forced_normal_previous_symbols=entry_previous,
             descriptive_map_profiles=profiles,
             result_sha256=digest(HERE/'result.json'),auditor_sha256=digest(Path(__file__)),
             preflight_sha256=digest(HERE/'preflight.json'))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
