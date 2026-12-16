"""Independent raw graph and integer difference-vector validation."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
receipt=json.loads((HERE/'result.json').read_bytes());bounds=json.loads((HERE/'bounds.json').read_bytes())
for name,value in receipt['hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
for name,value in bounds['hashes'].items():
    assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==value
full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(full)==9 and sum(map(len,full.values()))==1036
names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
windows=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]
assert len(receipt['results'])==len(bounds['results'])==28
for case,fit in zip(receipt['results'],bounds['results']):
    m,h,count=case['m'],case['h'],case['window_count'];L=83-m
    assert (fit['m'],fit['h'],fit['window_count'])==(m,h,count)
    rows=[full[p][h:] for p in names]
    graph={(p,t):set() for p,row in enumerate(rows) for t in range(len(row))}
    expected_equalities=[]
    def connect(a,b,kind):
        graph[a].add(b);graph[b].add(a)
        expected_equalities.append(dict(left=list(a),right=list(b),kind=kind))
    for a,s,b,t,n in windows[:count]:
        for i in range(1,n):
            connect((a,s+i-h),(b,t+i-h),'window')
    repeated=[]
    for p,row in enumerate(rows):
        for t,c in enumerate(row):
            earlier=[u for u in range(t) if row[u]==c]
            if earlier:
                u=earlier[-1];repeated.append((p,u,t,t-u))
                if t-u==2:
                    connect((p,u),(p,u+1),'xyx')
    assert case['equalities']==expected_equalities
    pending=set(graph);components=[]
    while pending:
        seen={min(pending)};todo=list(seen)
        while todo:
            x=todo.pop()
            for y in graph[x]-seen:
                seen.add(y);todo.append(y)
        pending-=seen;components.append(sorted(seen))
    components.sort(key=lambda g:g[0]);col={x:i for i,g in enumerate(components) for x in g}
    assert case['components']==[[list(x) for x in g] for g in components]
    edges=[]
    for p,u,t,g in repeated:
        if g<=L-m+1:
            edges.append(dict(source=col[p,u],target=col[p,t],cells=[[p,u],[p,t]],gap=g))
    assert edges==case['edges']
    assert fit['status']=='FEASIBLE_DIFFERENCE_RELAXATION'
    values=fit['values'];assert len(values)==len(components)
    assert all(isinstance(x,int) and 0<=x<m for x in values)
    assert all(1<=values[e['source']]-values[e['target']]<=e['gap']-1 for e in edges)
    # Independently compute longest strict path using recursive memoization.
    outgoing={i:[] for i in range(len(components))}
    for e in edges:
        outgoing[e['source']].append(e['target'])
    memo={}
    def longest(i):
        if i not in memo:
            memo[i]=max((longest(j)+1 for j in outgoing[i]),default=0)
        return memo[i]
    assert max(longest(i) for i in outgoing)==case['result']['longest_strict_path']
assert len(receipt['controls'])==14
assert all(c['result']['status']=='UNRESOLVED' for c in receipt['controls'])
print('PASS:28 independently rebuilt shared-input graphs and feasible integer difference vectors')
