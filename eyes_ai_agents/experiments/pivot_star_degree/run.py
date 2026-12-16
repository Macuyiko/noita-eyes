import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
PAIRS=list(itertools.combinations(range(13),2))


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def census(rows,h):
    graph={x:set() for x in range(83)};witness={}
    for p,row in enumerate(rows):
        for i in range(h,len(row)-1):
            a,b=row[i:i+2]
            if a==b:
                continue
            graph[a].add(b);graph[b].add(a)
            witness.setdefault((a,b),(p,i,i+1));witness.setdefault((b,a),(p,i,i+1))
    high=sorted(x for x in graph if len(graph[x])>=28)
    certificate=[]
    for c in high[:6]:
        neighbors=sorted(graph[c])[:28]
        certificate.append(dict(eye=c,neighbors=[dict(eye=d,raw_cells=list(witness[c,d])) for d in neighbors]))
    return dict(degrees=[len(graph[x]) for x in range(83)],high_degree=high,
                status='SIX_AUXILIARIES_REQUIRED' if len(high)>=6 else 'UNRESOLVED',certificate=certificate)


def tiny():
    count=0
    for n in range(3,14):
        for j,k in itertools.product(range(2,n),repeat=2):
            state=list(range(n));first={state[1],state[j]}
            state[0],state[1],state[j]=state[1],state[j],state[0]
            second={state[1],state[k]}
            assert len(first&second)==1 and first!=second
            count+=1
    # Exact boundary graph: pair nodes plus five unrestricted auxiliary nodes.
    pair_degrees=[sum(len(set(e)&set(f))==1 for f in PAIRS) for e in PAIRS]
    assert set(pair_degrees)=={22}
    assert all(d+5==27 for d in pair_degrees)
    negative={i:set(range(6,34)) for i in range(6)}
    assert len([i for i in negative if len(negative[i])>=28])==6
    return count


def source(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in lengths]
    codes=[[rng.randrange(16) for _ in range(n)] for n in lengths]
    rows=[]
    for initial,word in zip(starts,codes):
        state=initial[:];row=[]
        for code in word:
            if code>=11:
                row.append(labels[78+code-11])
            else:
                j=2+code;row.append(labels[PAIRS.index(tuple(sorted((state[1],state[j]))))])
                state[0],state[1],state[j]=state[1],state[j],state[0]
        rows.append(row)
    result=census(rows,0);aux=set(labels[78:])
    assert set(result['high_degree'])<=aux
    assert all(result['degrees'][x]<=27 for x in labels[:78])
    return dict(seed=seed,source_sha256=objhash(rows),input_sha256=objhash(codes),
                key_sha256=objhash(dict(labels=labels,starts=starts)),
                high_degree_count=len(result['high_degree']),status='PASS')


full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
rows=[full[p] for p in NAMES];small=tiny()
controls=[source(637000+i,list(map(len,rows))) for i in range(8)]
results=[dict(payload_raw_offset=h,payload_symbols=1036-9*h,**census(rows,h)) for h in (0,1,2)]
files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
         coordinates='zero-based header-inclusive half-open; named payload offset',
         full_corpus_symbols=1036,tiny_two_input_words=small,controls=controls,results=results)
(HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print([(r['payload_raw_offset'],r['status'],len(r['high_degree']),max(r['degrees'])) for r in results])
