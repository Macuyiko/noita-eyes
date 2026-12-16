from collections import deque
import hashlib,itertools,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p

def params(p):
    out=[]
    for a in range(1,p):
        for c in range(1,p):
            if a==c==1:continue
            out.append(dict(A=(a,0) if a!=1 else (1,1),B=(c,1) if a!=1 else (c,0)))
    return out

def necessary(maps,rows,p):
    # Different root and traversal: build the entire tree first, then derive
    # loop equations from original oriented edges, using Cramer's one-variable
    # consistency. Enumerate every internally injective free root literally.
    adjacent={i:[] for i in range(p)};edges=[]
    for k,m in maps.items():
        a,b=rows[k];inv=pow(a,-1,p)
        for x,y in m.items():
            edges.append((x,y,a,b));adjacent[x].append((y,a,b));adjacent[y].append((x,inv,(-inv*b)%p))
    remaining={x for x in adjacent if adjacent[x]};fixed={};allcomponents=[]
    while remaining:
        root=max(remaining);tree={root:(1,0)};queue=deque([root])
        while queue:
            x=queue.popleft();ax,bx=tree[x]
            for y,a,b in reversed(adjacent[x]):
                if y not in tree:tree[y]=(a*ax%p,(a*bx+b)%p);queue.append(y)
        remaining-=set(tree);equations=[]
        for x,y,a,b in edges:
            if x not in tree:continue
            u,v=tree[x];s,t=tree[y];equations.append(((s-a*u)%p,(a*v+b-t)%p))
        piv=next(((a,b) for a,b in equations if a),None)
        if piv:
            rootval=piv[1]*pow(piv[0],-1,p)%p
            if any((a*rootval-b)%p for a,b in equations):return None
            values={x:(a*rootval+b)%p for x,(a,b) in tree.items()}
            if len(set(values.values()))<len(values):return None
            fixed.update(values)
        else:
            if any(b for a,b in equations):return None
            roots=[z for z in range(p) if len({(a*z+b)%p for a,b in tree.values()})==len(tree)]
            if not roots:return None
        allcomponents.append(sorted(tree))
    if len(set(fixed.values()))!=len(fixed):return None
    return dict(fixed=fixed,components=allcomponents)

def third(maps,H,field,rows,p):
    anchors=[(x,y) for x,y in H.items() if x in field and y in field]
    if len(anchors)<2:return 'UNRESOLVED_NO_ANCHORS'
    x,y=anchors[0];u,v=next((u,v) for u,v in anchors[1:] if u!=x)
    slope=(field[v]-field[y])*pow((field[u]-field[x])%p,-1,p)%p;offset=(field[y]-slope*field[x])%p
    if not slope or any((field[b]-slope*field[a]-offset)%p for a,b in anchors):return 'ANCHOR_CONTRADICTION'
    got=necessary({**maps,'H1':H},{**rows,'H1':(slope,offset)},p)
    return 'LOCAL_SURVIVOR' if got else 'JOINT_GRAPH_CONTRADICTION'

def chart_ok(q,maps,rows,p):
    assert sorted(q)==list(range(p))
    assert all((q[y]-rows[k][0]*q[x]-rows[k][1])%p==0 for k,m in maps.items() for x,y in m.items())

def decode_maps(case):
    return {k:{int(x):y for x,y in m.items()} for k,m in case['maps'].items()},{int(x):y for x,y in case['H1'].items()}

corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,corpus.values()))==1036
actual,H=decode_maps(r['inputs']['actual'])
assert actual['A']==dict(zip(corpus['E4'][68:102],corpus['W4'][71:105]))
assert actual['B']==dict(zip(corpus['W1'][29:57],corpus['E2'][34:62]))
assert H==dict(zip(corpus['E2'][39:71],corpus['E2'][74:106]))
assert len(params(83))==6723
producer_params=[(a,b,c,d) for a in range(2,83) for c in range(1,83) for b,d in [(0,1)]]+[(1,1,c,0) for c in range(2,83)]
# Normalize checker ordering to the recorded parameter ordering by row values.
lookup={(*d['A'],*d['B']):d for d in params(83)}
summary={}
for name,inp in r['inputs'].items():
    maps,H1=decode_maps(inp);res=r['results'][name];saved={tuple((*s['rows']['A'],*s['rows']['B'])):s for s in res['local_survivors']}
    got={};third_counts={}
    for coeffs,rows in lookup.items():
        field=necessary(maps,rows,83)
        if field is None:continue
        got[coeffs]=field;status=third(maps,H1,field['fixed'],rows,83);third_counts[status]=third_counts.get(status,0)+1
        assert coeffs in saved and saved[coeffs]['third']['status']==status
        assert {int(x):v for x,v in saved[coeffs]['fixed'].items()}==field['fixed']
    assert set(got)==set(saved) and third_counts==res['third_counts']
    assert all(producer_params[s['index']]==coeffs for coeffs,s in saved.items())
    w=res['witness'];assert w is not None;chart_ok(w['q'],maps,w['rows'],83)
    assert 0<=res['packing_branches']<=200000
    if 'truth' in inp:
        truth=inp['truth'];chart_ok(truth['q'],{**maps,'H1':H1},truth['rows'],83)
        coeffs=tuple((*truth['rows']['A'],*truth['rows']['B']));assert coeffs in saved
        assert saved[coeffs]['third']['status'] in ['UNRESOLVED_NO_ANCHORS','LOCAL_SURVIVOR']
    summary[name]=dict(local_cases=len(got),complete_pair_chart=True,third=third_counts)

def tiny_oracle(maps):
    for q in itertools.permutations(range(5)):
        rows=[]
        for m in maps.values():
            pairs=list(m.items());x,y=pairs[0];u,v=pairs[1]
            a=(q[v]-q[y])*pow((q[u]-q[x])%5,-1,5)%5;b=(q[y]-a*q[x])%5
            if not a or any((q[y]-a*q[x]-b)%5 for x,y in pairs):break
            rows.append((a,b))
        if len(rows)==2:
            (a,b),(c,d)=rows
            if ((a-1)*d-(c-1)*b)%5:return True
    return False
positive_third_checks=0
for case in r['tiny']:
    maps={k:{int(x):y for x,y in m.items()} for k,m in case['maps'].items()}
    assert tiny_oracle(maps)==case['expected']
    local=[necessary(maps,p,5) for p in params(5)]
    assert any(x is not None for x in local)==case['expected']
    if case['expected']:
        for rows,field in zip(params(5),local):
            if field:
                assert third(maps,maps['A'],field['fixed'],rows,5)=='LOCAL_SURVIVOR'
                positive_third_checks+=1

rename=r['rename'];assert sorted(rename)==list(range(83));changed={k:{rename[x]:rename[y] for x,y in m.items()} for k,m in actual.items()}
changedH={rename[x]:rename[y] for x,y in H.items()};res=r['renamed'];counts={};survivors=[]
for i,coeffs in enumerate(producer_params):
    rows=lookup[coeffs];field=necessary(changed,rows,83)
    if field:
        survivors.append(i);status=third(changed,changedH,field['fixed'],rows,83);counts[status]=counts.get(status,0)+1
assert survivors==[s['index'] for s in res['local_survivors']] and counts==res['third_counts']==r['results']['actual']['third_counts']
primary=r['results']['actual']['witness'];transported=[None]*83
for x,y in enumerate(rename):transported[y]=primary['q'][x]
chart_ok(transported,changed,primary['rows'],83)
chart_ok(res['witness']['q'],changed,res['witness']['rows'],83)
used={x for m in actual.values() for pair in m.items() for x in pair};unused=sorted(set(range(83))-used);assert len(unused)==25
assert summary['actual']['third']==dict(ANCHOR_CONTRADICTION=1325,JOINT_GRAPH_CONTRADICTION=8)
out=dict(status='PASS',summary=summary,normalized_cases_per_dataset=6723,tiny_cases=128,unused_primary_symbols=unused,
    positive_third_checks=positive_third_checks,renamed_primary_witness_transport_verified=True,
    minimum_chart_variants_per_complete_pair_witness=math.factorial(len(unused)),
    result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
