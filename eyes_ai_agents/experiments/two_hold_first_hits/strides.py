import hashlib
import itertools
import json
import random
from pathlib import Path

from run import HERE,ROOT,NAMES,matching,objhash


def prepare(rows,stride,n=83):
    L=n-2;first=[[] for _ in range(n)]
    for row in rows:
        seen=set()
        for t,c in enumerate(row):
            if c not in seen:
                first[c].append(t);seen.add(c)
    widths=[[max(((q-stride*t)%L+1 for t in first[c]),default=0) for q in range(L)] for c in range(n)]
    held=[all(t>0 for t in first[c]) for c in range(n)]
    return widths,held


def sets_at(prepared,m):
    widths,held=prepared;L=len(widths)-2
    return [[q for q,w in enumerate(row) if w<=m]+([L,L+1] if held[c] else [])
            for c,row in enumerate(widths)]


def frontier(rows,stride):
    prepared=prepare(rows,stride);low,high=1,81;calls=0
    while low<high:
        middle=(low+high)//2;test=matching(sets_at(prepared,middle));calls+=1
        if test['status']=='RELAXED_MATCHING':
            high=middle
        else:
            low=middle+1
    success=matching(sets_at(prepared,low));calls+=1
    assert success['status']=='RELAXED_MATCHING'
    failure=matching(sets_at(prepared,low-1)) if low>1 else None;calls+=int(low>1)
    assert failure is None or failure['status']=='HALL_DEFICIT'
    return dict(stride=stride,minimum_relaxed_window=low,at_minimum=success,
                below_minimum=failure,matching_calls=calls)


def encode(initial,m,stride,codes):
    L=len(initial)-2;A=initial[:L];H=initial[L:];out=[]
    for p in codes:
        b=p%2;out.append(A[p]);A[p],H[b]=H[b],A[p];A=A[stride:]+A[:stride]
    return out


def tiny():
    checked=0
    for n in range(3,7):
        L=n-2
        for m in range(1,L+1):
            for stride in range(L):
                for codes in itertools.product(range(m),repeat=6):
                    row=encode(list(range(n)),m,stride,codes)
                    domains=sets_at(prepare([row],stride,n),m)
                    assert all(c in domains[c] for c in range(n))
                    checked+=1
    return checked


full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
raw=[full[p] for p in NAMES];tiny_words=tiny();controls=[]
for i,stride in enumerate((0,1,2,3,9,27,40,54,80)):
    rng=random.Random(633100+i);initial=rng.sample(range(83),83)
    codes=[[rng.randrange(37) for _ in range(len(row)-1)] for row in raw]
    rows=[encode(initial,37,stride,code) for code in codes]
    sets=sets_at(prepare(rows,stride),37)
    assert all(initial.index(c) in sets[c] for c in range(83))
    result=frontier(rows,stride);assert result['minimum_relaxed_window']<=37
    controls.append(dict(seed=633100+i,stride=stride,source_sha256=objhash(rows),input_sha256=objhash(codes),
                         key_sha256=objhash(initial),frontier=result,status='PASS'))
results=[]
for h in (0,1,2):
    rows=[row[h:] for row in raw]
    cases=[frontier(rows,stride) for stride in range(81)]
    minimum=min(c['minimum_relaxed_window'] for c in cases)
    results.append(dict(payload_raw_offset=h,cases=cases,minimum_over_strides=minimum))
    assert cases[1]['minimum_relaxed_window']==66
    print(h,minimum,[(c['stride'],c['minimum_relaxed_window']) for c in cases if c['minimum_relaxed_window']==minimum],flush=True)
files=[ROOT/'data/corpus.json',HERE/'run.py',HERE/'STRIDE_PLAN.md',Path(__file__)]
out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
         coordinates='zero-based header-inclusive half-open; named payload offset',
         full_corpus_symbols=1036,tiny_words=tiny_words,controls=controls,results=results)
(HERE/'strides.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
