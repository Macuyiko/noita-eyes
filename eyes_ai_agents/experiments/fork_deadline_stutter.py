from rotation_lower import setup,CORPUS
from itertools import combinations
from ortools.sat.python import cp_model as cp
from pathlib import Path
import random,json,hashlib
P=Path(__file__)
data=json.loads(CORPUS.read_bytes())['full']
def solve(rows,start,policy,clock=True,plant=None,limit=15,stutter=None):
    m=cp.CpModel()
    b={(k,t):m.new_bool_var('') for k,r in rows.items() for t in range(start,len(r))}
    for a,c in combinations(rows,2):
        same=True
        for t in range(start,min(len(rows[a]),len(rows[c]))):
            x=b[a,t];y=b[c,t]
            if rows[a][t]==rows[c][t]:m.add(x==y).only_enforce_if(same)
            else:m.add(x+y<=1).only_enforce_if(same)
            both=m.new_bool_var('')
            m.add(x==y).only_enforce_if(both)
            m.add(both<=same)
            m.add(x+y==1).only_enforce_if([same,~both])
            for i,j in [(a,c),(c,a)]:
                if t+1<len(rows[j]) and rows[i][t]==rows[j][t+1]:m.add(both==0)
            same=both
    if clock:
        for k,r in rows.items():
            for d in (82,84):
                for i in range(start,len(r)-d):
                    if r[i]==r[i+d]:
                        m.add_bool_or([b[k,t] for t in range(i,i+d+(d==82))])
    if policy:
        ties=[(('W1',59),('W1',89))] if policy==1 else list(setup(rows)[0].values())
        for (a,i),(c,j) in ties:
            m.add(b[a,i]==b[c,j])
            # From the same input slot, equal class updates transport the
            # emitted card through identical positions. A one-step mismatch
            # in return dates requires a different class somewhere.
            for u,v,s,t in [(a,c,i,j),(c,a,j,i)]:
                for d in range(1,min(len(rows[u])-s,len(rows[v])-t-1)):
                    if rows[u][s]!=rows[u][s+d] or rows[v][t]!=rows[v][t+d+1]:continue
                    diffs=[]
                    for z in range(1,d+1):
                        flag=m.new_bool_var('')
                        m.add(b[u,s+z]!=b[v,t+z]).only_enforce_if(flag)
                        diffs.append(flag)
                    m.add_bool_or(diffs)
    if stutter is not None:
        for t in range(25,28):m.add(b['E1',t]==b['W1',t])
        for t in range(25,stutter):m.add(b['E2',t]==0)
        if stutter<28:m.add(b['E2',stutter]==1)
    if plant is not None:
        for k,x in b.items():m.add(x==int(k in plant))
    m.minimize(sum(b.values()))
    solver=cp.CpSolver();solver.parameters.num_search_workers=8;solver.parameters.max_time_in_seconds=limit
    st=solver.solve(m)
    if st==cp.INFEASIBLE:return 'infeasible'
    assert st in [cp.OPTIMAL,cp.FEASIBLE]
    return dict(start=start,clock=clock,policy=policy,lower=solver.best_objective_bound,score=solver.objective_value,events={k:[i for i in range(start,len(r)) if solver.value(b[k,i])] for k,r in rows.items()})
def controls():
    rng=random.Random(2116)
    for seed in range(4):
        h=[0]+list(range(3,82,2));p=rng.sample(range(83),83)
        while p.index(0) in h:rng.shuffle(p)
        root=rng.sample(range(83),83);rows={};ev=set()
        for k in data:
            z=root;rows[k]=[]
            for t in range(len(data[k])):
                a=0 if rng.random()<.05 else rng.choice(h[1:])
                rows[k].append(z[a])
                if a==0:ev.add((k,t))
                z=z[1:]+z[:1] if a else [z[i] for i in p]
        solve(rows,0,0,True,ev)
if __name__=='__main__':
    out={}
    for clock in (False,True):
        for t in range(25,29):
            row=solve(data,1,60,clock,stutter=t)
            assert (t==28)==(row=='infeasible')
            out[str((clock,t))]=row
            print(clock,t,row if t==28 else row['lower'])
    files=[P,CORPUS,P.with_name('rotation_lower.py'),P.with_name('paperclip_three_distances.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,coordinates='raw zero-based header inclusive. raw1 common reset, 28 means no E2 trigger in 25:28',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
