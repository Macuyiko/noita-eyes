"""Independent first-occurrence domains, Hall bounds and unrotated sources."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
original=json.loads((HERE/'result.json').read_bytes())
strides=json.loads((HERE/'strides.json').read_bytes())
for receipt in (original,strides):
    for name,value in receipt['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
assert len(full)==9 and sum(map(len,full.values()))==1036


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def domains(rows,m,k):
    result=[]
    for c in range(83):
        times=[row.index(c) for row in rows if c in row]
        possible=set(range(83))
        for t in times:
            # Translate the read window back to possible initial positions.
            at_first={(p+k*t)%81 for p in range(m)}
            if t>0:
                at_first.update((81,82))
            possible &= at_first
        result.append(sorted(possible))
    return result


def check(answer,sets):
    if answer['status']=='RELAXED_MATCHING':
        assignment=answer['card_to_initial']
        assert len(assignment)==83 and sorted(assignment)==list(range(83))
        assert all(q in sets[c] for c,q in enumerate(assignment))
    else:
        assert answer['status']=='HALL_DEFICIT'
        left=answer['cards'];right=answer['positions']
        assert len(set(left))==len(left) and len(set(right))==len(right)
        neighbors=set().union(*(sets[c] for c in left))
        assert neighbors==set(right) and len(right)<len(left)


hall=0;match=0
for block in original['results']:
    h=block['payload_raw_offset'];rows=[full[p][h:] for p in names]
    assert block['payload_symbols']==1036-9*h
    assert len(block['cases'])==81 and block['minimum_relaxed_window']==66
    for case in block['cases']:
        sets=domains(rows,case['m'],1);assert sets==case['domains']
        check(case['result'],sets)
        if case['m']<66:
            assert case['result']['status']=='HALL_DEFICIT';hall+=1
        else:
            assert case['result']['status']=='RELAXED_MATCHING';match+=1
for block in strides['results']:
    h=block['payload_raw_offset'];rows=[full[p][h:] for p in names]
    assert len(block['cases'])==81
    for k,case in enumerate(block['cases']):
        assert case['stride']==k
        m=case['minimum_relaxed_window'];assert 1<=m<=81
        check(case['at_minimum'],domains(rows,m,k));match+=1
        if m>1:
            check(case['below_minimum'],domains(rows,m-1,k));hall+=1
        assert case['matching_calls']<=9
    assert block['minimum_over_strides']==min(c['minimum_relaxed_window'] for c in block['cases'])==59
    assert block['cases'][1]['minimum_relaxed_window']==66

source_moves=0
for control in original['controls']+strides['controls']:
    rng=random.Random(control['seed']);initial=rng.sample(range(83),83);m=control.get('m',37);k=control.get('stride',1)
    codes=[[rng.randrange(m) for _ in range(len(full[p])-1)] for p in names]
    rows=[]
    for ops in codes:
        # Unrotated registers, opposite to producer's mutable rotating row.
        A=initial[:81];H=initial[81:];row=[]
        for t,p in enumerate(ops):
            a=(p+k*t)%81;b=p%2
            row.append(A[a]);A[a],H[b]=H[b],A[a];source_moves+=1
        rows.append(row)
    assert objhash(initial)==control['key_sha256'] and objhash(codes)==control['input_sha256']
    assert objhash(rows)==control['source_sha256'] and control['status']=='PASS'
    sets=domains(rows,m,k)
    assert all(initial.index(c) in sets[c] for c in range(83))
    if 'frontier' in control:
        f=control['frontier'];assert f['minimum_relaxed_window']<=m
        check(f['at_minimum'],domains(rows,f['minimum_relaxed_window'],k))
        if f['minimum_relaxed_window']>1:
            check(f['below_minimum'],domains(rows,f['minimum_relaxed_window']-1,k))

tiny=0
for n in range(3,7):
    L=n-2
    for m in range(1,L+1):
        for k in range(L):
            for ops in itertools.product(range(m),repeat=6):
                A=list(range(L));H=[L,L+1];seen=set()
                for t,p in enumerate(ops):
                    a=(p+k*t)%L;b=p%2;c=A[a]
                    if c not in seen:
                        if c<L:
                            assert (c-k*t)%L<m
                        else:
                            assert t>0
                        seen.add(c)
                    A[a],H[b]=H[b],A[a]
                tiny+=1
assert tiny==strides['tiny_words']
out=dict(status='PASS',target_hall_certificates=hall,target_matchings=match,
         regenerated_source_moves=source_moves,tiny_stride_words=tiny,
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                 (HERE/'result.json',HERE/'strides.json',Path(__file__))})
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:',hall,'Hall certificates;',match,'matchings;',source_moves,'source moves;',tiny,'tiny stride words')
