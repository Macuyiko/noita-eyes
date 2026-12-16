"""Post-evaluation graph inventory, not a key or consistency certificate."""
import hashlib
import importlib.util
import json
from collections import Counter,deque
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]

def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+'.py'))
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module

def inventory(n,pairs):
    adjacent=[set() for _ in range(n)]; self_edges=0
    for a,b in pairs:
        if a==b: self_edges+=1
        else: adjacent[a].add(b); adjacent[b].add(a)
    seen=set(); components=[]
    for initial in range(n):
        if initial in seen: continue
        stack=[initial]; seen.add(initial); size=0
        while stack:
            v=stack.pop(); size+=1
            for w in adjacent[v]:
                if w not in seen: seen.add(w); stack.append(w)
        components.append(size)
    degree=[len(a) for a in adjacent]; queue=deque(i for i,d in enumerate(degree) if d<2)
    core=set(range(n))
    while queue:
        v=queue.popleft()
        if v not in core: continue
        core.remove(v)
        for w in adjacent[v]:
            degree[w]-=1
            if w in core and degree[w]<2: queue.append(w)
    junctions={v for v in core if degree[v]!=2}; paths=[]; traversed=set()
    for a in sorted(junctions):
        for b in sorted(adjacent[a]&core):
            if tuple(sorted((a,b))) in traversed: continue
            path=[a,b]; traversed.add(tuple(sorted((a,b)))); prev,v=a,b
            while v not in junctions:
                options=(adjacent[v]&core)-{prev}; assert len(options)==1
                w=next(iter(options)); traversed.add(tuple(sorted((v,w)))); path.append(w); prev,v=v,w
            paths.append(path)
    core_edges=sum(degree[v] for v in core)//2
    assert sum(len(path)-1 for path in paths)==core_edges,'pure degree-two cycle needs separate treatment'
    return dict(variables=n,edges=len(pairs),self_edges=self_edges,components=len(components),component_sizes=sorted(components,reverse=True),
        cycle_rank=len(pairs)-n+len(components),core_nodes=len(core),core_edges=core_edges,core_degree_counts=dict(sorted(Counter(degree[v] for v in core).items())),
        compressed_junctions=len(junctions),compressed_links=len(paths),path_edge_lengths=sorted(len(path)-1 for path in paths))

def main():
    producer=load('run'); checker=load('audit'); full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n][1:] for n in checker.A.NAMES]
    built,_=producer.build(rows,producer.PARAM,producer.WORDS)
    first=inventory(len(built[2]),built[4])
    other=checker.reconstruct(rows,checker.PARAM,checker.WORDS)
    second=inventory(len(other[2]),{(a,b) for a,b,_,_ in other[4]})
    assert first==second
    out=dict(status='PASS',scope='posthoc graph shape only; no binary relation composition or physical key',input_sha256=checker.A.digest(rows),
        graph=first,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'run.py',HERE/'audit.py',Path(__file__)]})
    (HERE/'graph_profile.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
