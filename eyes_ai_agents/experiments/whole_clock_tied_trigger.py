"""Common two-cut cipher with the maximum remaining E4/W4 equality budget."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import json,itertools
from ortools.sat.python import cp_model

def solve(rows,ties,events,stride,seconds,log):
    # Old-to-new phase before each read, including the extra advance after a trigger.
    phase={(p,t):(t+(stride-1)*sum(i<t for i in events.get(p,())))%83 for p,row in rows.items() for t in range(len(row))}
    graph={(p,c):[] for p,row in rows.items() for c in set(row)}
    for p,t,q,u in ties:
        a=(p,rows[p][t]);b=(q,rows[q][u]);d=phase[p,t]-phase[q,u]
        graph[a].append((b,d));graph[b].append((a,-d))
    model=cp_model.CpModel()
    used=[model.new_bool_var('ordinary') for _ in range(83)]
    for h in range(83):model.add(used[h]+used[(h+1)%83]<=1)
    for h in (0,82,stride):model.add(used[h]==0)
    components=[];orig=defaultdict(list);pos={}
    for root in graph:
        if root in pos:continue
        pos[root]=0;todo=[root];nodes=[]
        while todo:
            u=todo.pop();nodes.append(u)
            for v,d in graph[u]:
                target=(pos[u]+d)%83
                if v not in pos:pos[v]=target;todo.append(v)
                elif pos[v]!=target:return dict(status='origin contradiction')
        regular=set();rare=set()
        for p,c in nodes:
            for t,x in enumerate(rows[p]):
                if x==c:
                    (rare if t in events.get(p,()) else regular).add((pos[p,c]+phase[p,t])%83)
        possible={}
        for shift in range(83):
            mask={(h+shift)%83 for h in regular}
            if rare and {(h+shift)%83 for h in rare}!={0}:continue
            if mask&{0,82,stride} or any((h+1)%83 in mask for h in mask):continue
            lit=model.new_bool_var('placement')
            possible[shift]=lit
            for key in mask:model.add_implication(lit,used[key])
            for p,c in nodes:orig[p,(pos[p,c]+shift)%83].append(lit)
        if not possible:return dict(status='guarded component contradiction',nodes=nodes)
        model.add_exactly_one(possible.values());components.append((nodes,possible))
    for options in orig.values():model.add_at_most_one(options)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=seconds
    solver.parameters.log_to_stdout=False;solver.parameters.log_search_progress=True
    with log.open('w') as stream:
        solver.log_callback=stream.write;status=solver.solve(model)
    r=dict(status=solver.status_name(status),branches=solver.num_branches,conflicts=solver.num_conflicts,wall=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        origins={p:{} for p in rows}
        for nodes,domain in components:
            shift=next(h for h,b in domain.items() if solver.value(b))
            for p,c in nodes:origins[p][(pos[p,c]+shift)%83]=c
        roots={};heads={}
        for p,row in rows.items():
            f=origins[p];remaining=iter(sorted(set(range(83))-set(f.values())))
            deck=[f[i] if i in f else next(remaining) for i in range(83)]
            roots[p]=deck.copy();heads[p]=[]
            for t,c in enumerate(row):
                h=deck.index(c);heads[p].append(h)
                assert (h==0)==(t in events.get(p,()))
                step=stride if h==0 else 1;deck=deck[-step:]+deck[:-step]
            deck=roots[p].copy()
            for h,c in zip(heads[p],row):
                assert deck[h]==c
                step=stride if h==0 else 1;deck=deck[-step:]+deck[:-step]
        assert all(heads[p][t]==heads[q][u] for p,t,q,u in ties)
        hset=set(itertools.chain(*heads.values()))
        assert all((h+(stride if h==0 else 1))%83 not in hset for h in hset)
        r.update(heads=heads,roots=roots,readable=sorted(hset))
    return r
if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'west_clock_drop_ties.json',here/'whole_clock_trigger_replace.json',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    omissions,=json.loads(files[1].read_bytes())['survivors']
    west=[('E5',i,'W4',i+1+(i>=66)) for i in range(33,99)]
    other=[('E4',i,'W4',i+3) for i in range(68,102) if i not in omissions]
    east=[('E2',i,'E2',i+35) for i in range(39,71)]
    events={'E3':[44],'W3':[80]};res={}
    for name,ties in [('west_east',west+other+east),('west',west+other)]:
        r=solve(panels,ties,events,6,75,here/('two_cut_'+name+'.log'))
        print(name,r['status'],len(r.get('readable',[])),flush=True);res[name]=r
        if 'roots' in r:break
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=res,coords='All nine raw[0:end), two-cut rule ordinary +1, head0 +6 only at E3 raw44/W3 raw80. Private initial permutations. 66 E5/W4 ties and 29 E4/W4; additionally 32 E2 self ties in first arm. Exact physical checks; 16 workers 75 seconds per case. Whole target exposed.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
