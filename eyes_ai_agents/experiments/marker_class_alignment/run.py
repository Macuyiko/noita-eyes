import collections,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()

def component(edges,seeds):
    paths={s:[] for s in seeds};queue=collections.deque(seeds)
    while queue:
        v=queue.popleft()
        for i,(a,b,*_) in enumerate(edges):
            if a!=v and b!=v:continue
            w=b if a==v else a
            if w not in paths:paths[w]=paths[v]+[i];queue.append(w)
    return paths

def closure(edges,seeds):
    s=set(seeds)
    while True:
        old=set(s)
        for a,b,*_ in edges:
            if a in s or b in s:s.update((a,b))
        if old==s:return s

# Frozen recovery and damage fixture before actual graph.
tiny=[(0,2),(2,4),(1,3)]
assert set(component(tiny,[0]))==closure(tiny,[0])=={0,2,4}
assert set(component(tiny, [0,1]))==set(range(5))
assert closure(tiny+[(4,1)],[0])==set(range(5))
raw=(ROOT/'data/corpus.json').read_bytes()
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
rows=json.loads(raw)['full'];assert sum(map(len,rows.values()))==1036
windows=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]
edges=[]
for k,(na,a,nb,b,length) in enumerate(windows):
    forward={};back={}
    for j in range(length):
        x,y=rows[na][a+j],rows[nb][b+j]
        assert forward.setdefault(x,y)==y and back.setdefault(y,x)==x
        edges.append([x,y,k,j])
counts=collections.Counter(v for row in rows.values() for v in row)
records=[]
for seeds in ([0],[27],[0,27]):
    paths=component(edges,seeds);s=set(paths)
    assert s==closure(edges,seeds)
    crossing=[i for i,(a,b,*_) in enumerate(edges) if (a in seeds)!=(b in seeds)]
    positions={n:[i for i,v in enumerate(row) if v in s] for n,row in rows.items()}
    records.append(dict(seeds=seeds,minimum_class=sorted(s),paths=paths,seed_set_crossing_edges=crossing,
                        forced_marked_cells=sum(counts[v] for v in s),positions=positions))
result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
            plan_sha256=sha((P/'PLAN.md').read_bytes()),windows=windows,edges=edges,records=records,
            assumption='Context-independent marker class, equal membership at corresponding cells of all three primary windows. Not established plaintext or boundary alignment.')
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps([{k:v for k,v in r.items() if k not in ('positions','paths','seed_set_crossing_edges')} for r in records],indent=2))
