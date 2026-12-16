"""Independent tiny first-hit oracle/proofs and full-size UNKNOWN accounting."""
import gzip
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


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def requirements(rows,n):
    return [[row.index(c) for row in rows if c in row] for c in range(n)]


def valid(rows,n,cap,q,S=None):
    assert sorted(q)==list(range(n));L=n-2;heads=set()
    for c,times in enumerate(requirements(rows,n)):
        if q[c]<L:
            heads.update((q[c]-t)%L for t in times)
        else:
            assert not any(t==0 for t in times)
    assert len(heads)<=cap
    if S is not None:
        assert heads==set(S)


def check_tiny_result(rows,n,cap,r):
    anchor=rows[0][0];L=n-2;times=requirements(rows,n)
    assert r['anchor']==anchor and r['times']==times
    if r['status']=='SAT':
        valid(rows,n,cap,r['q'],r['S']);return
    if r['status']=='UNSAT_ANCHOR':
        assert len({-t%L for t in times[anchor]})>cap;return
    assert r['status']=='UNSAT'
    for index,node in enumerate(r['nodes']):
        R,U,S=(int(node[k],16) for k in ('R','U','S'));c=node['variable']
        assert R>>c&1 and S.bit_count()<=cap
        possible={}
        for q in range(n):
            if U>>q&1 or (q>=L and any(t==0 for t in times[c])):
                continue
            heads=set(p for p in range(L) if S>>p&1)
            if q<L:
                heads.update((q-t)%L for t in times[c])
            if len(heads)<=cap:
                possible[q]=sum(1<<p for p in heads)
        if node['kind']=='empty':
            assert not possible and not node['children']
        else:
            assert sorted(q for q,_ in node['children'])==sorted(possible)
            for q,j in node['children']:
                assert 0<=j<index
                child=r['nodes'][j]
                assert int(child['R'],16)==R^(1<<c)
                assert int(child['U'],16)==U|(1<<q)
                assert int(child['S'],16)==possible[q]
    root=r['nodes'][r['root']]
    assert int(root['R'],16)==((1<<n)-1)^(1<<anchor)
    assert int(root['U'],16)==1
    assert int(root['S'],16)==sum(1<<p for p in {-t%L for t in times[anchor]})


tiny=json.loads((HERE/'tiny.json').read_bytes());assert len(tiny)==16
oracle_keys=0
for case in tiny:
    rows=case['rows'];cap=case['cap'];times=requirements(rows,5);compatible=0
    for q in itertools.permutations(range(5)):
        good=False
        for S in itertools.combinations(range(3),cap):
            if all((q[c]<3 and all((q[c]-t)%3 in S for t in times[c])) or
                   (q[c]>=3 and all(t>0 for t in times[c])) for c in range(5)):
                good=True;break
        compatible+=good;oracle_keys+=1
    assert compatible==case['oracle_layout_count']
    assert (case['result']['status']=='SAT')==bool(compatible)
    check_tiny_result(rows,5,cap,case['result'])

source_moves=0;results=[]
for entry in receipt['results']:
    answer=json.loads(gzip.decompress((HERE/entry['file']).read_bytes()))
    assert answer['status']==entry['status']=='UNKNOWN' and answer['root'] is None
    assert answer['limit']=='TEST_CAP' and answer['tests']==20000000
    assert answer['states']==entry['states']<=250000
    assert len(answer['nodes'])<=answer['states']
    if entry['case']=='target':
        rows=[full[p][1:] for p in names]
    else:
        seed=int(entry['case']);source=json.loads((HERE/f'source_{seed}.json').read_bytes())
        rng=random.Random(seed);initial=rng.sample(range(83),83);heads=sorted(rng.sample(range(81),37))
        codes=[[rng.choice(heads) for _ in range(len(full[p])-1)] for p in names]
        rows=[]
        for code in codes:
            A=initial[:81];H=initial[81:];row=[]
            for t,p in enumerate(code):
                a=(p+t)%81;b=p%2;row.append(A[a]);A[a],H[b]=H[b],A[a];source_moves+=1
            rows.append(row)
        assert source['rows']==rows and source['initial']==initial and source['inputs']==codes
        assert source['heads']==heads and objhash(rows)==source['source_sha256']
        assert objhash(codes)==source['input_sha256']
        assert objhash(dict(initial=initial,heads=heads))==source['key_sha256']
        q=[initial.index(c) for c in range(83)];offset=q[rows[0][0]]
        normalized=[(x-offset)%81 if x<81 else x for x in q]
        valid(rows,83,37,normalized)
        assert normalized[rows[0][0]]==0
    assert answer['times']==requirements(rows,83) and answer['anchor']==rows[0][0]
    results.append(dict(case=entry['case'],status='UNKNOWN',tests=answer['tests'],
                        states=answer['states'],closed_partial_nodes=len(answer['nodes'])))
files=[p for p in HERE.iterdir() if p.suffix in ('.json','.gz') and p.name!='audit.json']
out=dict(status='PASS',tiny_oracle_initial_layouts=oracle_keys,regenerated_source_moves=source_moves,
         results=results,limitation='Full-size partial DAGs not domain-replayed; no complete root/no exclusion',
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
         checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:',oracle_keys,'tiny oracle layouts and complete tiny proofs;',source_moves,'source moves;three incomplete searches UNKNOWN')
