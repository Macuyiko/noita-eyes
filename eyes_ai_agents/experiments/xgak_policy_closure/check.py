import hashlib,json,itertools
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(rows,groups,n,r):
    states=[(name,t) for name,row in rows.items() for t in range(len(row)+1)]
    index={s:i for i,s in enumerate(states)}
    head=lambda s:index[s]*n+rows[s[0]][s[1]]
    observed={head((name,t)) for name,row in rows.items() for t in range(len(row))}
    roots=list(range(len(states)*n));size=[1]*len(roots)
    def find(v):
        if roots[v]!=v:roots[v]=find(roots[v])
        return roots[v]
    def join(x,y):
        a,b=find(x),find(y);assert a!=b
        if size[a]<size[b]:a,b=b,a
        roots[b]=a;size[a]+=size[b]
    for step in r['trace']:
        if step[0]=='anchor':
            _,g,x,y=step;heads={head(tuple(s)) for s in groups[g]};assert x in heads and y in heads
        else:
            _,a,b,u,v,x,y=step;assert a in observed and b in observed and find(a)==find(b) and find(u)==find(v)
            assert (u//n,v//n,x//n,y//n) in [(a//n,b//n,a//n+1,b//n+1),(a//n+1,b//n+1,a//n,b//n)]
            assert x%n==u%n and y%n==v%n
        join(x,y)
    if r['status']=='COLLISION':
        s=index[tuple(r['state'])];a,b=r['cards'];assert a!=b and find(s*n+a)==find(s*n+b);return
    assert r['status']=='NO_COLLISION'
    slots=[[find(s*n+x) for x in range(n)] for s in range(len(states))]
    assert all(len(set(row))==n for row in slots)
    groups2={}
    for x in observed:groups2.setdefault(find(x),[]).append(x//n)
    for group in groups2.values():
        for a,b in itertools.combinations(group,2):
            for left,right in [(0,1),(1,0)]:
                inv={v:i for i,v in enumerate(slots[b+left])}
                for x,rv in enumerate(slots[a+left]):
                    if rv in inv:assert slots[a+right][x]==slots[b+right][inv[rv]]
    used=set(groups2);edges=set()
    for row in slots:edges.update(itertools.combinations(sorted(set(row)&used),2))
    clique=[find(head(tuple(s))) for s in r['clique']]
    assert len(set(clique))==len(clique) and all(tuple(sorted(pair)) in edges for pair in itertools.combinations(clique,2))
    assert r['closed_classes']==len(used) and r['incompatibilities']==len(edges)
def main():
    d=json.loads((H/'result.json').read_bytes());c=json.loads((ROOT/'data/corpus.json').read_bytes())
    assert d['corpus_sha256']==sha(ROOT/'data/corpus.json') and d['plan_sha256']==sha(H/'PLAN.md') and d['code_sha256']==sha(H/'run.py')
    rows={n:c['full'][n][1:] for n in c['names']}
    for p in d['policies']:
        source=Path(p['source']);assert sha(source)==p['sha256'];q=json.loads(source.read_bytes());g=q.get('policy',q)['groups']
        assert p['groups']==[[[n,t-1] for n,t in group] for group in g]
        assert p['result']['original_classes']==1027-sum(len(x)-1 for x in g)
        check(rows,p['groups'],83,p['result'])
    for e in d['examples']:check(e['rows'],e['groups'],e['n'],e['result'])
    check({'A':[0,0],'B':[1,2]},[[('A',0),('B',0)],[('A',1),('B',1)]],3,d['negative'])
    check(rows,d['joined']['groups'],83,d['joined']['result'])
    p=d['policies'][0];lookup={tuple(cell):i for i,g in enumerate(p['groups']) for cell in g}
    assert all(('E4',t-1) in lookup and lookup['E4',t-1]==lookup.get(('E5',t)) for t in range(67,91))
    assert c['full']['E4'][67]==c['full']['E4'][90]==26
    assert [c['full']['E5'][t] for t in [68,91]]==[54,73]
    result=dict(status='PASS',direct_raw_run={'E4':[67,91],'E5':[68,92],'shared_steps':24,'contradictory_image':[26,54,73]},result_sha256=sha(H/'result.json'),checker_sha256=sha(H/'check.py'))
    (H/'check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
