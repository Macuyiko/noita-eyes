from clip_subset import *
import ortools
W=Path(__file__)
rng=random.Random(2136)
def sha(x):return hashlib.sha256(x).hexdigest()
def audit_positions():
    totals=Counter()
    for a,l in itertools.combinations(range(83),2):
        for h in range(82):
            x=h+int(h>=a);y=h+int(h>=l)
            # All turns capable of leaving x in the pair
            for turn in ((x-a)%83,(x-l)%83):
                u=(x-turn)%83;v=(y-turn)%83
                if v not in (a,l):continue
                if x==y:
                    assert u==v
                    totals['same']+=1
                elif l==82 and a==0:
                    assert ((x-a)%83)==((y-l)%83)==h+1
                    totals['wrap']+=1
                else:
                    assert l==a+1 and h==a and u==l and v==a
                    totals['flip']+=1
    return totals
def spanning():
    drop=json.loads(Y.with_suffix('.json').read_bytes())['drop']
    start=subset(drop)
    edges=[]
    for e in reversed(start):
        if not any(set(e[:2])<=set(g) for g in components(edges)):edges.append(e)
    assert sorted(components(edges))==sorted(components(start))
    assert len(edges)==36 and len(components(edges))==20
    return edges
def confirm(edges):
    H=components(edges)
    index={j:H.index(g) for j,g in enumerate(G) if g in H}
    active=sorted({x for on,off in cases for x in on+off if x in index})
    for code in itertools.product((0,1),repeat=len(active)):
        flags={i for i,v in zip(active,code) if v}
        assert any(set(on)<=flags and not set(off)&flags for on,off in cases)
    results=[]
    for on,off in cases:
        if not set(on)<=set(index):continue
        model,b,sp,_=strong(data,edges,[index[j] for j in on])
        for j in off:
            if j in index:model.add(sp[index[j]]==0)
        s=cp_model.CpSolver();s.parameters.num_search_workers=12;s.parameters.max_time_in_seconds=20
        st=s.solve(model)
        record=dict(on=on,off=[j for j in off if j in index],status=s.status_name(st),branches=s.num_branches,elapsed=s.wall_time)
        print(record,flush=True)
        results.append(record);assert st==cp_model.INFEASIBLE
    return results
def plant(edges,a,l,force):
    H=components(edges)
    fixed=[H.index(G[j]) for j in force]
    circle=rng.sample(range(83),83)
    allowed=[h for h in range(82) if h<a or h>=l or l==a+1]
    turns=[0]*82
    for h in allowed:
        turns[h]=0 if l==a+1 and h==a else (h+int(h>=l)-rng.choice((a,l)))%83
    inputs={(k,t):rng.choice(allowed) for k,row in data.items() for t in range(1,len(row))}
    for j,g in enumerate(H):
        h=a if j in fixed else rng.choice(allowed)
        for u in g:inputs[u]=h
    rows={};bits={};origins=[]
    for k,row in data.items():
        r=row[:1];o=(circle.index(r[-1])-rng.choice((a,l)))%83
        origins.append(o)
        for t in range(1,len(row)):
            vis=circle[o:]+circle[:o];vis.remove(r[-1])
            h=inputs[k,t];r.append(vis[h]);o=(o+turns[h])%83
            rel=(circle.index(r[-1])-o)%83
            assert rel in (a,l)
            bits[k,t]=int(rel==l)
        rows[k]=r
    norm=pow(l-a,-1,83)
    for g in H:
        assert len({((circle.index(rows[k][i])-circle.index(rows[k][i-1]))*norm-bits[k,i]+bits[k,i-1])%83 for k,i in g})==1
    m,b,sp,_=strong(rows,edges,fixed)
    for u,v in b.items():m.add(v==bits[u])
    for g,x in zip(H,sp):m.add(x==int(l==a+1 and inputs[g[0]]==a))
    s=cp_model.CpSolver();s.parameters.num_search_workers=4;s.parameters.max_time_in_seconds=1
    assert s.solve(m) in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    return dict(pair=[a,l],force=force,key=sha(bytes(circle+turns+origins+[a,l])),inputs=sha(bytes(inputs[u] for u in sorted(inputs))))
if __name__=='__main__':
    edges=spanning();proof=confirm(edges)
    totals=audit_positions()
    plants=[]
    for a in [0,1,7,30,40,60,80,81]:
        for force in [[],[4],[4,6],[8],[25]]:
            plants.append(plant(edges,a,a+1,force))
    for a,l in [(0,2),(20,81),(0,81),(1,82),(8,12),(30,70),(5,26),(30,32)]:
        plants.append(plant(edges,a,l,[]))
    print(len(plants),totals)
    files=[C,W,P,Q,Y,Z,Y.with_suffix('.json'),Z.with_suffix('.json'),Y.with_name('clip_project.py')]
    obj=dict(coords='Raw zero based header inclusive, body [1,end), all exposed. Subset selected retrospectively.',seed=2136,ortools=ortools.__version__,edges=edges,cells=len({(k,i-d) for e in edges for k,i in e[:2] for d in (0,1)}),groups={j:g for j,g in enumerate(G) if g in components(edges)},proof=proof,counts=totals,plants=plants,hashes={v.name:sha(v.read_bytes()) for v in files})
    W.with_suffix('.json').write_text(json.dumps(obj,indent=2))
