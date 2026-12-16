from fork_deadline_cost import *
P=Path(__file__)
def solve42(rows,branch,policy=True,plant=None,clock=True):
    m=cp.CpModel()
    b={(k,t):m.new_bool_var('') for k,r in rows.items() for t in range(1,len(r))}
    for a,c in combinations(rows,2):
        same=True
        for t in range(1,min(len(rows[a]),len(rows[c]))):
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
    if branch:
        for t in range(25,28):m.add(b['E1',t]==b['W1',t])
        for t in range(25,branch):m.add(b['E2',t]==0)
        m.add(b['E2',branch]==1)
    if plant:
        for u,v in b.items():m.add(v==int(u in plant))
    # For each observed repeat link the two input ranks if all intervening updates are ordinary.
    # Also enforce distinct entry ranks and a common destination of trigger card.
    if clock:
        q=m.new_int_var_from_domain(cp.Domain.from_values(list(range(1,83,2))),'')
        heads={x:m.new_int_var(0,41,'') for x in b}
        for u,h in heads.items():
            m.add(h==0).only_enforce_if(b[u]);m.add(h!=0).only_enforce_if(~b[u])
        for k,r in rows.items():
            for i,j in combinations(range(1,len(r)),2):
                if r[i]!=r[j]:continue
                gap=[~b[k,t] for t in range(i+1,j)]
                d=(j-i)%83
                m.add(heads[k,i]-heads[k,j]==(d if d%2==0 else d-83)//2).only_enforce_if(gap+[~b[k,i]])
                m.add(q-2*heads[k,j]==((d-1)%83 if ((d-1)%83)%2 else ((d-1)%83)-83)).only_enforce_if(gap+[b[k,i]])
    if policy:
        for u,v in setup(rows)[0].values():
            m.add(b[u]==b[v])
            if clock:m.add(heads[u]==heads[v])
    m.minimize(sum(b.values()))
    solver=cp.CpSolver();s=solver.parameters;s.num_search_workers=8;s.max_time_in_seconds=15
    status=solver.solve(m)
    result=dict(branch=branch,policy=policy,clock=clock,status=solver.status_name(status),bound=solver.best_objective_bound)
    if status in (cp.OPTIMAL,cp.FEASIBLE):
        result.update(cost=solver.objective_value,events={k:[i for i in range(1,len(r)) if solver.value(b[k,i])] for k,r in rows.items()})
    return result
def plants():
    rng=random.Random(2117)
    for it in range(5):
        row={};ev=set();root=rng.sample(range(83),83)
        rule=rng.sample(range(83),83)
        while rule.index(0)%2==0:rng.shuffle(rule)
        for k in data:
            row[k]=[0];z=root
            for t in range(1,len(data[k])):
                h=0 if rng.random()<.07 else rng.randrange(1,42)*2
                if not h:ev.add((k,t))
                row[k].append(z[h]);z=z[1:]+z[:1] if h else [z[i] for i in rule]
        assert solve42(row,None,False,ev)['status']=='OPTIMAL'
if __name__=='__main__':
    plants()
    out=[]
    for policy in [False,True]:
        for branch in [None,25,26,27]:
            x=solve42(data,branch,policy)
            print(x,flush=True);out.append(x)
    files=[P,CORPUS,P.with_name('rotation_lower.py'),P.with_name('fork_deadline_cost.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,seed=2117,controls=5,coordinates='raw zero-based header inclusive. start 1',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
