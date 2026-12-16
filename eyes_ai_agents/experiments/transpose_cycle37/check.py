import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text());deps=[R/'data/corpus.json',P.parent/'transpose_circle/result.json',P.parent/'transpose_tight37/result.json',P/'run.py',P/'worker.py',P/'PLAN.md']
for key,p in zip(['corpus_sha256','prior_sha256','tight_result_sha256','code_sha256','worker_sha256','plan_sha256'],deps):assert r[key]==sha(p)
for folder in ['transpose_circle','transpose_tight37']:
    base=P.parent/folder;ap=base/'audit.json';a=json.loads(ap.read_text());assert a['status']=='PASS' and sha(base/'check.py')==a['checker_sha256'] and sha(base/'result.json')==a['result_sha256']
    for rel,h in a['dependencies'].items():assert sha(R/rel)==h
    deps.extend([ap,base/'check.py'])
assert sum(map(len,json.loads(deps[0].read_text())['full'].values()))==1036
old=json.loads(deps[1].read_text());tight=json.loads(deps[2].read_text())
def allowed(w,cert):
    n=len(w);u=cert['u'];v=cert['v'];lam=cert['lam']
    assert sum(u)+sum(v)==cert['cost']
    assert all(u[a]+v[b]<=(lam if a==b else w[a][b]) for a in range(n) for b in range(n))
    return [[a,b] for a in range(n) for b in range(n) if u[a]+v[b]==(lam if a==b else w[a][b])]
def check_job(saved,w,cert,cap):
    path=P/(saved['name']+'.json');job=json.loads(path.read_text());deps.append(path)
    assert sha(path)==saved['input_sha256'] and saved['worker_sha256']==r['worker_sha256']
    assert job==dict(n=len(w),cap=cap,arcs=allowed(w,cert))
    receipt=saved['receipt'];assert receipt['terminal'] and not receipt['timed_out'] and receipt['exit']==0
    op=path.with_suffix('.out.json');output=json.loads(op.read_text());deps.append(op)
    assert output==saved['output'] and output['job_sha256']==sha(path) and output['ortools']=='9.14.6206'
    selected=output['selected']
    if selected is None:return
    n=len(w);assert len(selected)==n and {a for a,b in selected}==set(range(n)) and {b for a,b in selected}==set(range(n))
    assert all(edge in job['arcs'] for edge in selected)
    S=[a for a,b in selected if a==b];assert len(S)==cap
    following=dict(selected);start=min(set(range(n))-set(S));cycle=[start];b=following[start]
    while b!=start:assert b not in cycle;cycle.append(b);b=following[b]
    assert set(cycle)==set(range(n))-set(S)
    positions={};pos=0
    for a in cycle:positions[str(a)]=pos;pos+=w[a][following[a]]
    assert pos==n and len(set(positions.values()))==n-cap
    if 'geometry' in saved:assert saved['geometry']==dict(S=sorted(S),hole_cycle=cycle,hole_positions=positions,input_slots=[i for i in range(n) if i not in positions.values()],gap_sum=n)
for f,source in zip(r['fixtures'][:2],tight['calibration']):check_job(f,source['weights'],source['certificate'],2)
assert r['fixtures'][0]['output']['selected'] is not None and r['fixtures'][1]['output']['status']=='INFEASIBLE'
w=[[0 if a==b else 10 for b in range(83)] for a in range(83)];u=[2]*37+[1]*9+[2]*37
for a in range(46):w[a][(a+1)%46]=u[a]
check_job(r['fixtures'][2],w,dict(lam=2,u=u,v=[0]*83,cost=157),37)
assert r['fixtures'][2]['output']['selected'] is not None
for saved,source in zip(r['actual'],old['actual']):
    cert=next(x for x in source['fit']['certificates'] if x['lam']==2);check_job(saved,source['fit']['weights'],cert,37)
    assert saved['h']==source['h'] and saved['output']['selected'] is None
    assert 'training' not in saved and 'reserve' not in saved and 'partial_key_sha256' not in saved
assert r['control_status']=='CIRCUIT_UNRUN_PRIOR_DUAL_EXCLUDES_37'
# Post-native min-hole cycle-cover audit: valid but NOT an exclusion.
coverp=P/'cover_certificate.json';cover=json.loads(coverp.read_text());deps.extend([coverp,P/'extract_certificate.py',P/'AUDIT_EXTENSION.md'])
assert cover['prior_sha256']==r['prior_sha256'] and cover['helper_sha256']==sha(P.parent/'transpose_circle/run.py') and cover['code_sha256']==sha(P/'extract_certificate.py') and cover['protocol_sha256']==sha(P/'AUDIT_EXTENSION.md')
for record,source in zip(cover['records'],old['actual']):
    cert=next(x for x in source['fit']['certificates'] if x['lam']==2);edges=set(map(tuple,allowed(source['fit']['weights'],cert)));new=record['certificate'];p=new['assignment'];n=83
    assert sorted(p)==list(range(n))
    matrix=[[int(a!=b) if (a,b) in edges else 1000 for b in range(n)] for a in range(n)]
    assert all(new['u'][a]+new['v'][b]<=matrix[a][b] for a in range(n) for b in range(n))
    assert all(new['u'][a]+new['v'][p[a]]==matrix[a][p[a]] and (a,p[a]) in edges for a in range(n))
    assert new['cost']==sum(matrix[a][p[a]] for a in range(n))==sum(new['u'])+sum(new['v'])==record['minimum_holes']
    assert record['excluded37']==(new['cost']>46)==False
# Independent actual exclusion: closed sets prove BOTH paths need the same cut.
cutp=P/'cut_certificate.json';cut=json.loads(cutp.read_text());deps.extend([cutp,P/'extract_cut.py',P/'CUT_AUDIT_PLAN.md'])
assert cut['prior_sha256']==r['tight_result_sha256'] and cut['code_sha256']==sha(P/'extract_cut.py') and cut['protocol_sha256']==sha(P/'CUT_AUDIT_PLAN.md')
verified=[]
for item,source in zip(cut['records'],old['actual']):
    cert=next(x for x in source['fit']['certificates'] if x['lam']==2);w=source['fit']['weights'];graph=[[] for _ in range(83)]
    for a,b in allowed(w,cert):
        if a!=b:graph[a].append(b)
    proof=item['certificate'];assert proof is not None;v=proof['removed'];a=proof['a'];b=proof['b'];A=set(proof['reachable_a']);B=set(proof['reachable_b'])
    assert len({v,a,b})==3 and a in A and b in B and b not in A and a not in B and v not in A|B
    assert all(y==v or y in A for x in A for y in graph[x]) and all(y==v or y in B for x in B for y in graph[x])
    assert cert['u'][a]+cert['v'][a]<2 and cert['u'][b]+cert['v'][b]<2
    assert cert['cost']==157==83+2*37 and item['h']==source['h']
    verified.append(dict(h=item['h'],excluded_cap=37,cut=v,forced_holes=[a,b]))
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},native_statuses=[x['output']['status'] for x in r['actual']],exclusion_basis='Independent closed-set cut certificate, NOT native INFEASIBLE or failed cover audit',verified=verified)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
