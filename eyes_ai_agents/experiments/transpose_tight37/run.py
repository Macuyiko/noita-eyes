import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def components(graph):
    n=len(graph);seen=set();finish=[]
    def dfs(a):
        seen.add(a)
        for b in graph[a]:
            if b not in seen:dfs(b)
        finish.append(a)
    for a in range(n):
        if a not in seen:dfs(a)
    reverse=[[] for _ in range(n)]
    for a in range(n):
        for b in graph[a]:reverse[b].append(a)
    seen=set();out=[]
    def collect(a,group):
        seen.add(a);group.append(a)
        for b in reverse[a]:
            if b not in seen:collect(b,group)
    for a in reversed(finish):
        if a not in seen:
            group=[];collect(a,group);out.append(sorted(group))
    return sorted(out)
def inspect(w,certificate,cap):
    n=len(w);lam=certificate['lam'];u=certificate['u'];v=certificate['v'];assignment=certificate['assignment'];D=certificate['cost']
    matrix=[[lam if a==b else w[a][b] for b in range(n)] for a in range(n)]
    assert sorted(assignment)==list(range(n)) and sum(matrix[a][assignment[a]] for a in range(n))==D==sum(u)+sum(v)
    assert all(u[a]+v[b]<=matrix[a][b] for a in range(n) for b in range(n))
    assert all(u[a]+v[assignment[a]]==matrix[a][assignment[a]] for a in range(n))
    bound=n+lam*cap;out=dict(n=n,cap=cap,lam=lam,optimum=D,upper_bound=bound)
    if D>bound:return dict(out,status='EXCLUDED_DUAL')
    if D<bound:return dict(out,status='UNKNOWN_SLACK')
    assert lam>0 and D>n+lam*(cap-1)
    graph=[[b for b in range(n) if a!=b and u[a]+v[b]==w[a][b]] for a in range(n)]
    forced=[a for a in range(n) if u[a]+v[a]!=lam];scc=components(graph)
    eligible=[group for group in scc if len(group)>=n-cap and set(forced)<=set(group)]
    seen=set();cycles=[]
    for a in range(n):
        if a not in seen:
            cycle=[];b=a
            while b not in seen:seen.add(b);cycle.append(b);b=assignment[b]
            cycles.append(cycle)
    return dict(out,status='UNKNOWN_GEOMETRY' if eligible else 'EXCLUDED_SCC',graph=graph,forced_holes=forced,components=scc,eligible_components=eligible,assignment_cycles=cycles,assignment_diagonals=sum(len(c)==1 for c in cycles))
def fixtures():
    output=[]
    for negative in [False,True]:
        n=6;w=[[0 if a==b else 10 for b in range(n)] for a in range(n)]
        if negative:
            for a,b,cost in [(0,1,1),(1,0,2),(2,3,1),(3,2,2)]:w[a][b]=cost
            u=[1,2,1,2,2,2];v=[0]*6;assignment=[1,0,3,2,4,5]
        else:
            for a,b,cost in [(0,1,1),(1,2,1),(2,3,1),(3,0,3)]:w[a][b]=cost
            u=[1,1,1,2,2,2];v=[1,0,0,0,0,0];assignment=[1,2,3,0,4,5]
        cert=dict(lam=2,u=u,v=v,assignment=assignment,cost=10)
        assert min(sum(2 if i==p[i] else w[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))==10
        result=inspect(w,cert,2);assert result['status']==('EXCLUDED_SCC' if negative else 'UNKNOWN_GEOMETRY')
        output.append(dict(negative=negative,weights=w,certificate=cert,result=result))
    return output
def main():
    cal=fixtures();cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,json.loads(cp.read_text())['full'].values()))==1036
    prior=P.parent/'transpose_circle/result.json';r=json.loads(prior.read_text());actual=[];controls=[];plants=[]
    for kind,out in [('actual',actual),('controls',controls)]:
        for item in r[kind]:
            cert=next(x for x in item['fit']['certificates'] if x['lam']==2)
            out.append(dict(h=item['h'],result=inspect(item['fit']['weights'],cert,37)))
    for plant in r['plants']:
        cert=next(x for x in plant['fit']['certificates'] if x['lam']==2);out=inspect(plant['fit']['weights'],cert,37)
        assert not out['status'].startswith('EXCLUDED');plants.append(dict(h=plant['h'],result=out))
    renamed=[]
    for item in r['actual']:
        mapping=[(17*a+9)%83 for a in range(83)];w=[[0]*83 for _ in range(83)];cert=next(x for x in item['fit']['certificates'] if x['lam']==2);u=[0]*83;v=[0]*83;p=[0]*83
        for a in range(83):
            u[mapping[a]]=cert['u'][a];v[mapping[a]]=cert['v'][a];p[mapping[a]]=mapping[cert['assignment'][a]]
            for b in range(83):w[mapping[a]][mapping[b]]=item['fit']['weights'][a][b]
        out=inspect(w,dict(lam=2,u=u,v=v,assignment=p,cost=cert['cost']),37);assert out['status']==actual[item['h']]['result']['status'];renamed.append(out)
    result=dict(corpus_sha256=sha(cp),prior_sha256=sha(prior),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),calibration=cal,actual=actual,controls=controls,plants=plants,renamed=renamed)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([dict(h=x['h'],status=x['result']['status'],forced=len(x['result'].get('forced_holes',[])),scc_sizes=sorted(map(len,x['result'].get('components',[])),reverse=True),eligible=list(map(len,x['result'].get('eligible_components',[]))),assignment_diagonals=x['result'].get('assignment_diagonals')) for x in actual]))
if __name__=='__main__':main()
