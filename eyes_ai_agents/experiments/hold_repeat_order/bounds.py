import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
source=HERE/'result.json'
receipt=json.loads(source.read_bytes());results=[]
for case in receipt['results']:
    n=len(case['components']);edges=[]
    for j,e in enumerate(case['edges']):
        a,b=e['source'],e['target'];g=e['gap']
        edges.append((a,b,-1,dict(kind='return_lower',return_edge=j)))
        edges.append((b,a,g-1,dict(kind='return_upper',return_edge=j)))
    for i in range(n):
        edges.append((n,i,case['m']-1,dict(kind='domain_upper',variable=i)))
        edges.append((i,n,0,dict(kind='domain_lower',variable=i)))
    distance=[0]*(n+1);previous={};last=None
    for iteration in range(n+1):
        last=None
        for j,(a,b,c,reason) in enumerate(edges):
            if distance[b]>distance[a]+c:
                distance[b]=distance[a]+c;previous[b]=(a,j);last=b
        if last is None:
            break
    if last is None:
        values=[x-distance[n] for x in distance[:n]]
        assert all(0<=x<case['m'] for x in values)
        assert all(1<=values[e['source']]-values[e['target']]<=e['gap']-1 for e in case['edges'])
        result=dict(status='FEASIBLE_DIFFERENCE_RELAXATION',values=values,passes=iteration+1)
    else:
        x=last
        for _ in range(n+1):
            x=previous[x][0]
        start=x;cycle=[]
        while True:
            x,j=previous[x];cycle.append(j)
            if x==start:
                break
        cycle.reverse()
        assert sum(edges[j][2] for j in cycle)<0
        result=dict(status='NEGATIVE_CYCLE',edges=[edges[j] for j in cycle])
    results.append(dict(m=case['m'],h=case['h'],window_count=case['window_count'],**result))
out=dict(hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                 (source,HERE/'BOUNDS_PLAN.md',Path(__file__))},results=results)
(HERE/'bounds.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print({s:sum(x['status']==s for x in results) for s in sorted({x['status'] for x in results})})
