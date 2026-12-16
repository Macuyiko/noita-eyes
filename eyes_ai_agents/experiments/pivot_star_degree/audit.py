"""Independent occurrence-neighbor and inverse-position checks."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
receipt=json.loads((HERE/'result.json').read_bytes())
for name,value in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
assert len(full)==9 and sum(map(len,full.values()))==1036
rows=[full[p] for p in names]


def neighbors(rows,h):
    result=[]
    for c in range(83):
        around=set()
        for row in rows:
            for t in [i for i in range(h,len(row)) if row[i]==c]:
                if t>h:
                    around.add(row[t-1])
                if t+1<len(row):
                    around.add(row[t+1])
        around.discard(c);result.append(around)
    return result


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


witnesses=0
for case in receipt['results']:
    h=case['payload_raw_offset'];graph=neighbors(rows,h)
    assert [len(s) for s in graph]==case['degrees']
    high=[c for c,s in enumerate(graph) if len(s)>=28]
    assert high==case['high_degree'] and len(high)>=6
    assert case['status']=='SIX_AUXILIARIES_REQUIRED' and case['payload_symbols']==1036-9*h
    assert len(case['certificate'])==6
    assert len({x['eye'] for x in case['certificate']})==6
    for node in case['certificate']:
        c=node['eye'];assert len(node['neighbors'])==28
        assert len({x['eye'] for x in node['neighbors']})==28
        for edge in node['neighbors']:
            d=edge['eye'];p,i,j=edge['raw_cells']
            assert h<=i and j==i+1<len(rows[p])
            assert {rows[p][i],rows[p][j]}=={c,d} and c!=d
            witnesses+=1

source_moves=0
for control in receipt['controls']:
    rng=random.Random(control['seed']);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in names]
    inputs=[[rng.randrange(16) for _ in range(len(full[p]))] for p in names]
    generated=[]
    for initial,codes in zip(starts,inputs):
        where={c:i for i,c in enumerate(initial)};row=[]
        for code in codes:
            if code>=11:
                row.append(labels[78+code-11])
            else:
                j=code+2
                pivot=next(c for c,v in where.items() if v==0)
                common=next(c for c,v in where.items() if v==1)
                selected=next(c for c,v in where.items() if v==j)
                a,b=sorted((common,selected));rank=a*(25-a)//2+b-a-1
                row.append(labels[rank]);where[common]=0;where[selected]=1;where[pivot]=j
            source_moves+=1
        generated.append(row)
    assert objhash(generated)==control['source_sha256'] and objhash(inputs)==control['input_sha256']
    assert objhash(dict(labels=labels,starts=starts))==control['key_sha256']
    graph=neighbors(generated,0);high={c for c,s in enumerate(graph) if len(s)>=28}
    assert high<=set(labels[78:]) and len(high)==control['high_degree_count']==5
    assert all(len(graph[c])<=27 for c in labels[:78])

# Check the geometric upper bound independently at every possible pair.
pairs=list(itertools.combinations(range(13),2))
assert all(sum(len(set(e)^set(f))==2 for f in pairs)==22 for e in pairs)
assert receipt['tiny_two_input_words']==sum((n-2)**2 for n in range(3,14))==506
out=dict(status='PASS',raw_adjacency_witnesses=witnesses,regenerated_source_moves=source_moves,
         universal_h2_high_labels=receipt['results'][2]['high_degree'],
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/'result.json',Path(__file__))})
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:',witnesses,'raw neighbor witnesses;',source_moves,'independent source moves')
