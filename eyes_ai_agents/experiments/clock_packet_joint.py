"""Fit equal-head hypotheses as packet-position differences across private decks."""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path
from ortools.sat.python import cp_model
from clock_rotating_packets import source,here


def fit(rows,cycles,edges):
    sites=defaultdict(list)
    graph=defaultdict(list)
    for n,r in rows.items():
        for i,c in enumerate(r[1:],1):sites[n,c].append(i-1)
    for n,i,m,j in edges:
        a,b=(n,rows[n][i]),(m,rows[m][j])
        graph[a].append((b,i-j))
        graph[b].append((a,j-i))
    components=[]
    todo={(n,c) for n in rows for c in range(83)}
    while todo:
        start=min(todo)
        stack=[start];delta={start:0}; defects=[]
        while stack:
            a=stack.pop()
            for b,d in graph[a]:
                if b not in delta:
                    delta[b]=delta[a]+d;stack.append(b)
                else:defects.append(delta[a]+d-delta[b])
        todo.difference_update(delta)
        components.append((delta,defects))
    model=cp_model.CpModel()
    covers=defaultdict(list)
    choices=[]
    sizes=[]
    for delta,defects in components:
        options=[]
        offset=0
        for L in cycles:
            if not any(d%L for d in defects):
                for x in range(L):
                    layout={a:offset+(x+d)%L for a,d in delta.items()}
                    keys={(a[0],slot) for a,slot in layout.items()}
                    if len(keys)!=len(delta):continue
                    if any((x+d+t)%L not in range(0,L-1,2) for a,d in delta.items() for t in sites[a]):continue
                    v=model.new_bool_var('')
                    options.append((v,layout))
                    for cell in keys:covers[cell].append(v)
            offset+=L
        sizes.append(len(options))
        if not options:
            return dict(status='empty component',nodes=[list(key) for key in delta]),''
        model.add_exactly_one(v for v,_ in options)
        choices.append(options)
    for n in rows:
        for x in range(83):model.add_exactly_one(covers[n,x])
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=45
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    log=[];solver.log_callback=log.append
    status=solver.solve(model)
    out=dict(status=solver.status_name(status),smallest=min(sizes),branches=solver.num_branches,conflicts=solver.num_conflicts)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        decks={n:[None]*83 for n in rows}
        for opts in choices:
            mapping=next(v for b,v in opts if solver.value(b))
            for (n,c),slot in mapping.items():decks[n][slot]=c
        tapes={}
        for n,r in rows.items():
            assert sorted(decks[n])==list(range(83))
            tape=[]
            for t,c in enumerate(r[1:]):
                rootpos=decks[n].index(c)
                offset=0
                for L in cycles:
                    if rootpos<offset+L:break
                    offset+=L
                local=(rootpos-offset+t)%L
                assert local in range(0,L-1,2)
                tape.append(offset+local)
            tapes[n]=tape
        assert all(tapes[n][i-1]==tapes[m][j-1] for n,i,m,j in edges)
        out.update(decks=decks,key_hash=sha256(json.dumps(decks,sort_keys=True).encode()).hexdigest())
    return out,'\n'.join(log)


if __name__=='__main__':
    rows=json.loads(source.read_bytes())['full']
    base=here/'clock_rotating_packets.json'
    rel=here.parent/'data/relations.json'
    cycles=json.loads(base.read_bytes())['result']['cycles']
    weak=set()
    for n,i,m,j,L in json.loads(rel.read_bytes())['windows']:
        counts=Counter(rows[n][i:i+L])
        weak.update((n,i+t,m,j+t) for t in range(L) if counts[rows[n][i+t]]>1)
    opening={(n,i,m,i) for n,m,end in [('E1','W1',25),('E1','E2',25),('E4','W4',21),('E4','E5',21)]
             for i in range(1,end)}
    res={}
    with gzip.open(Path(__file__).with_suffix('.log.gz'),'wt',encoding='utf8') as f:
        for label,edges in [('weak',weak),('openings',opening),('both',weak|opening)]:
            out,log=fit(rows,cycles,sorted(edges))
            f.write(log);res[label]=dict(**out,edges=sorted(edges))
            print(label,len(edges),out['status'],out.get('nodes',''),flush=True)
    paths=(source,rel,base,Path(__file__))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=res,cycles=cycles,
        coordinates='All raw[1,end), zero-based raw head-equality pairs; repeated-label offsets only within stored relation examples; two optional literal opening groups. No held-out observations.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
