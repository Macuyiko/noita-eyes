"""Independent unrotated-register/source/oracle checks, no solver import."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
TRAIN=['E1','W1','E2','E4','W4','E5'];EVAL=['W2','E3','W3']
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),
         ('E4',68,'W4',71,34),('E1',33,'W1',33,17)]

def read(path):
    return json.loads(path.read_bytes())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def encode(initial,m,codes):
    L=len(initial)-m;A=list(range(L));H=list(range(L,len(initial)));row=[]
    for t,p in enumerate(codes):
        a=(p+t)%L;row.append(initial[A[a]])
        A[a],H[p]=H[p],A[a]
    return row


def decode(initial,m,row):
    n=len(initial);L=n-m;origin={c:i for i,c in enumerate(initial)}
    A=list(range(L));H=list(range(L,n));codes=[]
    for t,c in enumerate(row):
        if origin[c] not in A:
            return dict(valid=False,failure=t,codes=codes)
        a=A.index(origin[c]);p=(a-t)%L
        if p>=m:
            return dict(valid=False,failure=t,codes=codes)
        codes.append(p);A[a],H[p]=H[p],A[a]
    return dict(valid=True,codes=codes)


def release_check(initial,m,rows,codes):
    L=len(initial)-m;origin={c:i for i,c in enumerate(initial)};events=0
    for p,row in rows.items():
        ps=codes[p];phases=[(x+t)%L for t,x in enumerate(ps)];last={}
        for t,c in enumerate(row):
            a=phases[t]
            if c in last:
                u=last[c]
                s=next(v for v in range(u+1,t) if ps[v]==ps[u])
                assert phases[s]==a and all(phases[v]!=a for v in range(s+1,t))
            elif origin[c]<L:
                assert a==origin[c] and a not in phases[:t]
            else:
                j=origin[c]-L;s=ps.index(j)
                assert s<t and phases[s]==a and a not in phases[s+1:t]
            events+=1;last[c]=t
    return events


receipt=read(HERE/'result.json')
for name,value in receipt['hashes'].items():
    assert sha(Path(name))==value
full=read(ROOT/'data/corpus.json')['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
assert receipt['target_fits']==0 and receipt['target_symbols_loaded']==1036
tiny=read(HERE/'tiny.json');assert len(tiny)==16
tiny_keys=0
for test in tiny:
    rows=test['rows'];compatible=[]
    for key in itertools.permutations(range(5)):
        decoded={p:decode(key,2,row) for p,row in rows.items()}
        if all(x['valid'] for x in decoded.values()):
            compatible.append(list(key))
            release_check(key,2,rows,{p:x['codes'] for p,x in decoded.items()})
    assert len(compatible)==test['oracle_count']
    fit=test['fit'];assert ('initial' in fit)==bool(compatible)
    if compatible:
        assert fit['initial'] in compatible
        assert all(encode(fit['initial'],2,fit['codes'][p])==row for p,row in rows.items())
    tiny_keys+=120

events=0;case_results=[]
for result in receipt['results']:
    seed=result['seed'];source=read(HERE/f'source_{seed}.json')
    training=read(HERE/f'input_{seed}.json');fit=read(HERE/f'fit_{seed}.json')
    rng=random.Random(seed);initial=rng.sample(range(83),83)
    assert initial==source['initial']
    positions=[(p,t) for p in NAMES for t in range(len(full[p])-1)]
    graph={x:set() for x in positions};expected_ties=[]
    for a,s,b,t,n in WINDOWS:
        for i in range(1,n):
            x=(a,s+i-1);y=(b,t+i-1)
            graph[x].add(y);graph[y].add(x);expected_ties.append([list(x),list(y)])
    components=[];pending=set(positions)
    while pending:
        seen={min(pending)};todo=list(seen)
        while todo:
            x=todo.pop()
            for y in graph[x]-seen:
                seen.add(y);todo.append(y)
        components.append(seen);pending-=seen
    col={x:j for j,g in enumerate(components) for x in g};draws={}
    for x in positions:
        draws[col[x]]=rng.randrange(37)
    codes={p:[draws[col[p,t]] for t in range(len(full[p])-1)] for p in NAMES}
    assert codes==source['codes']
    rows={p:encode(initial,37,codes[p]) for p in NAMES}
    assert rows==source['rows']
    assert objhash(rows)==source['source_sha256'] and objhash(codes)==source['input_sha256']
    assert objhash(initial)==source['key_sha256']
    assert all(decode(initial,37,row)==dict(valid=True,codes=codes[p]) for p,row in rows.items())
    events+=release_check(initial,37,rows,codes)
    assert list(training['rows'])==TRAIN and training['equalities']==expected_ties
    assert training['rows']=={p:rows[p] for p in TRAIN}
    assert sum(map(len,training['rows'].values()))==667
    assert sum(len(rows[p]) for p in EVAL)==360
    assert fit['wall_limit']==300 and fit['workers']==1 and fit['seed']==631
    if 'initial' in fit:
        assert objhash(fit['initial'])==fit['key_sha256']
        assert all(decode(fit['initial'],37,rows[p])==dict(valid=True,codes=fit['codes'][p]) for p in TRAIN)
        events+=release_check(fit['initial'],37,training['rows'],fit['codes'])
        predictions={p:decode(fit['initial'],37,rows[p]) for p in EVAL}
        e=result['evaluation'];assert e['predictions']==predictions
        correct=sum(sum(a==b for a,b in zip(predictions[p]['codes'],codes[p])) for p in EVAL)
        valid=sum(len(predictions[p]['codes']) for p in EVAL)
        assert e['correct']==correct and e['valid']==valid and e['total']==360
        assert result['gate_passed']==(correct==valid==360 and all(x['valid'] for x in predictions.values()))
    else:
        assert result['evaluation'] is None and not result['gate_passed']
        assert fit['status']=='UNKNOWN',fit['status']
    case_results.append(dict(seed=seed,status=fit['status'],gate=result['gate_passed']))
assert receipt['gate_passed']==(len(case_results)==2 and all(c['gate'] for c in case_results))
pinned=read(HERE/'pinned.json')
for name,value in pinned['hashes'].items():
    assert sha(HERE/name)==value
assert pinned['status']=='OPTIMAL' and pinned['wall_limit']==30 and pinned['workers']==1
assert pinned['key_sha256']==read(HERE/'source_631000.json')['key_sha256']
first_fit=read(HERE/'fit_631000.json')
assert {k:v for k,v in pinned['counts'].items() if k!='build_seconds'}=={
    k:v for k,v in first_fit['counts'].items() if k!='build_seconds'}
assert len(receipt['results'])==1 and not (HERE/'source_631001.json').exists()
files=[p for p in HERE.glob('*.json') if p.name!='audit.json']
out=dict(status='PASS',tiny_initial_keys=tiny_keys,physical_release_events=events,cases=case_results,
         fully_pinned_native_status=pinned['status'],
         hashes={p.name:sha(p) for p in files},checker_sha256=sha(Path(__file__)),
         limitation='No native branch replay, full-size model-proto certificate or proof of exclusion')
save_path=HERE/'audit.json';save_path.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:',tiny_keys,'tiny oracle keys;',events,'literal unrotated release events;',case_results)
