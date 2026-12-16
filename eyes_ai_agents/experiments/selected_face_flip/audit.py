import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def gap_graph(rows,start):
    candidates={a:set(range(83))-{a} for a in range(83)}
    for row in rows.values():
        positions={a:[] for a in range(83)}
        for i in range(start,len(row)):
            positions[row[i]].append(i)
        for a,where in positions.items():
            for i,j in zip(where,where[1:]):
                candidates[a]&=set(row[i+1:j])
    return {(a,b) for a,b in itertools.combinations(range(83),2)
            if b in candidates[a] and a in candidates[b]}

def inspect(rows,fit):
    start=fit['start'];allowed=gap_graph(rows,start)
    assert allowed==set(map(tuple,fit['allowed']))
    isolated=[a for a in range(83) if not any(a in p for p in allowed)]
    assert isolated==fit['isolated']
    assert len(allowed)+len(fit['rejected'])==3403
    rejected=set()
    for r in fit['rejected']:
        a,b=r['pair'];w=r['witness'];row=rows[w['panel']]
        i,j=w['start'],w['end']
        assert start<=i<j<=len(row)
        assert {w['repeated'],w['absent']}=={a,b}
        assert row[i]==row[j-1]==w['repeated']
        assert not any(x in (a,b) for x in row[i+1:j-1])
        assert (a,b) not in allowed and (a,b) not in rejected
        rejected.add((a,b))
    assert allowed|rejected==set(itertools.combinations(range(83),2))
    return allowed

def main():
    source=ROOT/'data/corpus.json';record=HERE/'result.json';poolfile=HERE/'pools.json'
    result=json.loads(record.read_bytes());pools=json.loads(poolfile.read_bytes())
    for r in (result,pools):
        assert all(digest(ROOT/path)==h for path,h in r['hashes'].items())
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    for p in result['plants']:
        rng=random.Random(p['seed']);labels=list(range(83));rng.shuffle(labels)
        assert p['faces']==[labels[i:i+2] for i in range(0,82,2)] and p['auxiliary']==labels[82]
        initial=list(range(41));rng.shuffle(initial)
        front=[rng.randrange(2) for _ in range(41)]
        assert initial==p['initial'] and front==p['orientation']
        pair_of={v:i for i,pair in enumerate(p['faces']) for v in pair}
        for panel,shape in rows.items():
            marker=rng.randrange(len(shape));deck=initial[:];face=front[:]
            for t,eye in enumerate(p['rows'][panel]):
                expected_input=41 if t==marker else rng.randrange(41)
                assert expected_input==p['inputs'][panel][t]
                if eye==p['auxiliary']:
                    assert expected_input==41
                    continue
                card=pair_of[eye];rank=deck.index(card)
                assert rank==expected_input and p['faces'][card][face[card]]==eye
                face[card]=1-face[card]
                deck.remove(card);deck=[card]+deck
            # Invert each input update in reverse order.
            for code in reversed(p['inputs'][panel]):
                if code==41:
                    continue
                card=deck.pop(0);deck.insert(code,card);face[card]=1-face[card]
            assert deck==initial and face==front
        for start in (0,1,2):
            allowed=gap_graph(p['rows'],start)
            assert all(tuple(sorted(pair)) in allowed for pair in p['faces'])
    cases=0
    for n in range(11):
        for word in itertools.product((0,1),repeat=n):
            gaps=True
            for a in (0,1):
                where=[i for i,x in enumerate(word) if x==a]
                gaps &= all(1-a in word[i+1:j] for i,j in zip(where,where[1:]))
            assert gaps==all(a!=b for a,b in zip(word,word[1:]))
            cases+=1
    assert cases==result['binary_cases']==2047
    permutation=list(range(83));random.Random(618999).shuffle(permutation)
    assert permutation==result['control_permutation']
    renamed={p:[permutation[x] for x in row] for p,row in rows.items()}
    audits=[]
    previous=set()
    for fit,control,pool in zip(result['results'],result['controls'],pools['results'],strict=True):
        allowed=inspect(rows,fit);controlled=inspect(renamed,control)
        assert previous<=allowed;previous=allowed
        assert {tuple(sorted((permutation[a],permutation[b]))) for a,b in allowed}==controlled
        assert set(x for row in rows.values() for x in row[fit['start']:])==set(range(83))
        assert not any({tuple(sorted((a,b))),tuple(sorted((a,c))),tuple(sorted((b,c)))}<=allowed
                       for a,b,c in itertools.combinations(range(83),3))
        chosen=[tuple(p) for p in pool['maximum_matching']]
        assert all(p in allowed for p in chosen)
        assert len({v for p in chosen for v in p})==2*len(chosen)
        graph={a:set() for a in range(83)}
        for a,b in allowed:
            graph[a].add(b);graph[b].add(a)
        unseen=set(range(83));component_sizes=[]
        while unseen:
            todo=[min(unseen)];reached=set(todo)
            while todo:
                new=graph[todo.pop()]-reached;reached.update(new);todo.extend(new)
            component_sizes.append(len(reached));unseen-=reached
        bound=sum(n//2 for n in component_sizes)
        assert bound==len(chosen)==pool['matching_upper_bound']
        assert pool['minimum_pools']==83-bound==len(pool['pools'])
        assert sorted(x for p in pool['pools'] for x in p)==list(range(83))
        for panel,row in rows.items():
            cursors=pool['phases'][panel][:];emitted=[]
            for code in pool['inputs'][panel]:
                group=pool['pools'][code]
                emitted.append(group[cursors[code]])
                cursors[code]=(cursors[code]+1)%len(group)
            assert emitted==row[fit['start']:]
        audits.append(dict(start=fit['start'],isolated=len(fit['isolated']),allowed_pairs=len(allowed),
                           exact_matching=bound,exact_minimum_pools=83-bound))
    paths=[source,record,poolfile,HERE/'run.py',HERE/'pools.py',HERE/'PLAN.md',HERE/'POOL_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},plants=6,binary_cases=cases,
                independent_gap_graphs=True,all_raw_certificates=True,results=audits)
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='hashes'}))

if __name__=='__main__':
    main()
