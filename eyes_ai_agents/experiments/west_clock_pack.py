"""Pack translated connected components of origin slots under one right rotation."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import itertools,json,random
from ortools.sat.python import cp_model

def shapes(rows,ties):
    graph={(p,c):[] for p,w in rows.items() for c in set(w)}
    for p,t,q,u in ties:
        a=(p,rows[p][t]);b=(q,rows[q][u])
        graph[a].append((b,t-u));graph[b].append((a,u-t))
    pos={};out=[]
    for a in graph:
        if a in pos:continue
        pos[a]=0;todo=[a];comp=[]
        while todo:
            u=todo.pop();comp.append(u)
            for v,d in graph[u]:
                x=(pos[u]+d)%83
                if v not in pos:pos[v]=x;todo.append(v)
                elif pos[v]!=x:return [],'origin cycle'
        roots={p:[pos[v] for v in comp if v[0]==p] for p in rows}
        if any(len(s)!=len(set(s)) for s in roots.values()):return [],'origin collision'
        read={(pos[v]+t)%83 for v in comp for t,c in enumerate(rows[v[0]]) if c==v[1]}
        if any((x+1)%83 in read for x in read):return [],'adjacent reads in one component'
        out.append(([(p,c,pos[p,c]) for p,c in comp],roots,read))
    return sorted(out,key=lambda item:-len(item[2])),None

def solve(rows,ties,cap,budget,log,known=None):
    parts,why=shapes(rows,ties)
    if why:return dict(status='INFEASIBLE',reason=why)
    model=cp_model.CpModel()
    vars=[];orig=defaultdict(list);used=[model.new_bool_var(f'h{i}') for i in range(83)]
    for i,(nodes,roots,read) in enumerate(parts):
        group=[model.new_bool_var(f'q{i}_{j}') for j in range(83)]
        vars.append(group);model.add_exactly_one(group)
        if i==0:model.add(group[0]==1)
        for j,var in enumerate(group):
            for x in read:model.add_implication(var,used[(x+j)%83])
            for p,slots in roots.items():
                for x in slots:orig[p,(x+j)%83].append(var)
    for choices in orig.values():model.add_at_most_one(choices)
    for x in range(83):model.add(used[x]+used[(x+1)%83]<=1)
    model.add(sum(used)<=cap)
    if known:
        offsets=[]
        for nodes,_,_ in parts:
            p,c,v=nodes[0];k=(known[p].index(c)-v)%83
            assert all((known[p].index(c)-v)%83==k for p,c,v in nodes)
            offsets.append(k)
        for vs,k in zip(vars,offsets):model.add_hint(vs[(k-offsets[0])%83],1)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=budget;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with log.open('w',encoding='utf8') as stream:
        solver.log_callback=stream.write;status=solver.solve(model)
    r=dict(status=solver.status_name(status),branches=solver.num_branches,conflicts=solver.num_conflicts,wall=solver.wall_time,components=len(parts))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        origins={p:{} for p in rows}
        for (nodes,_,_),vs in zip(parts,vars):
            j=next(i for i,v in enumerate(vs) if solver.value(v))
            for p,c,v in nodes:origins[p][(v+j)%83]=c
        heads={};decks={}
        for p,row in rows.items():
            f=origins[p];remaining=iter(sorted(set(range(83))-set(f.values())))
            deck=[f[i] if i in f else next(remaining) for i in range(83)]
            decks[p]=deck.copy();heads[p]=[]
            for c in row:
                h=deck.index(c);heads[p].append(h)
                deck=deck[-1:]+deck[:-1]
            deck=decks[p].copy()
            for c,h in zip(row,heads[p]):
                assert deck[h]==c;deck=deck[-1:]+deck[:-1]
        assert all(heads[p][t]==heads[q][u] for p,t,q,u in ties)
        mask=set(itertools.chain(*heads.values()))
        assert len(mask)<=cap and not any((h+1)%83 in mask for h in mask)
        r.update(heads=heads,roots=decks,distinct=len(mask))
    return r

def plant(rows,ties,seed):
    rng=random.Random(seed)
    guard=rng.sample(list(range(0,82,2)),32)
    heads={p:rng.choices(guard,k=len(w)) for p,w in rows.items()}
    for p,t,q,u in ties:heads[q][u]=heads[p][t]
    roots={p:rng.sample(range(83),83) for p in rows}
    return {p:[roots[p][(h-t)%83] for t,h in enumerate(seq)] for p,seq in heads.items()},roots

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    rows={p:panels[p] for p in ('E5','W4')}
    ties=[('E5',t,'W4',t+1+(t>=66)) for t in range(33,99)]
    ctrl,roots=plant(rows,ties,20280)
    check=solve(ctrl,ties,37,30,here/'west_clock_pack_plant.log',roots)
    assert 'roots' in check
    target=solve(rows,ties,41,90,here/'west_clock_pack_target.log')
    print({k:v for k,v in target.items() if k not in ('heads','roots')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(target=target,control=check,plant_key_sha=sha256(bytes(roots['E5']+roots['W4'])).hexdigest(),coords='Both complete raw[0:end) panels E5,W4. Only E5 raw[33:99) heads tied to West raw[34:67)+[68:101). Private roots, fixed right rotation each cell, common anywhere readable slots with universal no doubles. 41 unrestricted cap by odd cycle maximum. Previously exposed. 16 workers; target 90 seconds.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
