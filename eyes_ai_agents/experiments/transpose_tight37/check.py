import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text());deps=[R/'data/corpus.json',P.parent/'transpose_circle/result.json',P/'run.py',P/'PLAN.md']
for field,p in zip(['corpus_sha256','prior_sha256','code_sha256','plan_sha256'],deps):assert r[field]==sha(p)
base=P.parent/'transpose_circle';audit=json.loads((base/'audit.json').read_text());assert audit['status']=='PASS' and sha(base/'check.py')==audit['checker_sha256'] and sha(base/'result.json')==audit['result_sha256']
for rel,h in audit['dependencies'].items():assert sha(R/rel)==h
deps.extend([base/'audit.json',base/'check.py'])
assert sum(map(len,json.loads(deps[0].read_text())['full'].values()))==1036
def inspect(w,cert,cap):
    n=len(w);lam=cert['lam'];u=cert['u'];v=cert['v'];a=cert['assignment'];D=cert['cost'];matrix=[[lam if i==j else w[i][j] for j in range(n)] for i in range(n)]
    assert sorted(a)==list(range(n)) and D==sum(matrix[i][a[i]] for i in range(n))==sum(u)+sum(v)
    assert all(u[i]+v[j]<=matrix[i][j] for i in range(n) for j in range(n))
    assert all(u[i]+v[a[i]]==matrix[i][a[i]] for i in range(n))
    upper=n+lam*cap;out=dict(n=n,cap=cap,lam=lam,optimum=D,upper_bound=upper)
    if D>upper:return dict(out,status='EXCLUDED_DUAL')
    if D<upper:return dict(out,status='UNKNOWN_SLACK')
    assert D>n+lam*(cap-1)
    graph=[[j for j in range(n) if j!=i and u[i]+v[j]==matrix[i][j]] for i in range(n)]
    reach=[(1<<i)|sum(1<<j for j in graph[i]) for i in range(n)]
    for k in range(n):
        for i in range(n):
            if reach[i]>>k&1:reach[i]|=reach[k]
    components=[];seen=set()
    for i in range(n):
        if i not in seen:
            group=[j for j in range(n) if reach[i]>>j&1 and reach[j]>>i&1];components.append(group);seen.update(group)
    components.sort();forced=[i for i in range(n) if u[i]+v[i]<lam]
    eligible=[group for group in components if len(group)>=n-cap and all(x in group for x in forced)]
    cycles=[];seen=set()
    for i in range(n):
        if i not in seen:
            group=[];j=i
            while j not in seen:seen.add(j);group.append(j);j=a[j]
            cycles.append(group)
    return dict(out,status='UNKNOWN_GEOMETRY' if eligible else 'EXCLUDED_SCC',graph=graph,forced_holes=forced,components=components,eligible_components=eligible,assignment_cycles=cycles,assignment_diagonals=sum(len(c)==1 for c in cycles))
for fixture in r['calibration']:
    w=fixture['weights'];cert=fixture['certificate'];assert inspect(w,cert,2)==fixture['result']
    assert min(sum(2 if i==p[i] else w[i][p[i]] for i in range(6)) for p in itertools.permutations(range(6)))==10
prior=json.loads(deps[1].read_text())
for category in ['actual','controls','plants']:
    for saved,source in zip(r[category],prior[category]):
        cert=next(x for x in source['fit']['certificates'] if x['lam']==2)
        assert saved['h']==source['h'] and inspect(source['fit']['weights'],cert,37)==saved['result']
for source,saved in zip(prior['actual'],r['renamed']):
    mapping=[(17*i+9)%83 for i in range(83)];cert=next(x for x in source['fit']['certificates'] if x['lam']==2);w=[[0]*83 for _ in range(83)];u=[0]*83;v=[0]*83;a=[0]*83
    for i in range(83):
        u[mapping[i]]=cert['u'][i];v[mapping[i]]=cert['v'][i];a[mapping[i]]=mapping[cert['assignment'][i]]
        for j in range(83):w[mapping[i]][mapping[j]]=source['fit']['weights'][i][j]
    assert inspect(w,dict(lam=2,u=u,v=v,assignment=a,cost=cert['cost']),37)==saved
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},actual_statuses=[x['result']['status'] for x in r['actual']],eligible_component_sizes=[list(map(len,x['result']['eligible_components'])) for x in r['actual']])
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
