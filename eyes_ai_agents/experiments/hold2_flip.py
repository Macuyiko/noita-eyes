from hold2_offset import *
from ortools.sat.python import cp_model as cp
src=Path(__file__)
def test(tok,edges,parity,plant=None):
    X,H=residues(tok,edges)
    other=set(tok.values())-set(X)
    assert len(set(tok.values()))==82
    n=cp.CpModel()
    b=lambda:n.new_bool_var('')
    side={x:b() for x in X}
    used=[b() for i in range(41)]
    both=[b() for i in range(41)]
    choices={};ms=defaultdict(list)
    for x in X:
        forced=[y for y in X if y!=x and X[y]==X[x]]
        opts=forced or sorted(other)
        assert len(forced)<=1
        for y in opts:
            v=b();choices[x,y]=v;ms[y].append(v)
            if forced:n.add(side[x]!=side[y])
        n.add_exactly_one([choices[x,y]for y in opts])
    for m in ms.values():n.add_at_most_one(m)
    # Index occurrences by panel and preceding visit parity.
    seen=defaultdict(Counter);bits={};R={}
    for u,x in tok.items():
        k,i=u
        if x in X:
            r=R[u]=(X[x]-i)%41
            z=bits[u]=b()
            q=sum(v for (t,y),v in choices.items() if t==x and seen[k][y]%2)
            offset=(seen[k][x]+(i-2)*parity)%2
            n.add(z+2*b()==side[x]+q+offset)
            n.add(z==used[r]).only_enforce_if(both[r].Not())
        seen[k][x]+=1
    for a,c in edges:
        if a in bits:
            assert R[a]==R[c];n.add(bits[a]==bits[c])
    # Cost for every residue that must occur, plus a second head for splits.
    for i in range(41):
        if i not in H:n.add(both[i]==0)
    if plant:
        initial,heads=plant
        for (x,y),v in choices.items():n.add(v==int((initial[x]-initial[y])%82==41))
        for x,v in side.items():n.add(v==initial[x]%2)
        n.add(sum(both)+len(H)<=len(heads))
    n.minimize(sum(both)+len(H))
    solver=cp.CpSolver();solver.parameters.num_search_workers=8;solver.parameters.max_time_in_seconds=30
    status=solver.solve(n)
    out=dict(status=solver.status_name(status),lb=solver.best_objective_bound,branches=solver.num_branches,secs=solver.wall_time)
    if status in (cp.OPTIMAL,cp.FEASIBLE):
        out.update(cost=solver.objective_value,split=[i for i in range(41) if solver.value(both[i])])
    print(parity,out,flush=True)
    return out
def ctrl(s):
    rng=random.Random(2261000+s);deck=rng.sample(range(83),83)
    heads=rng.sample(range(82),46)
    rows={};groups={};edges=[]
    for k,row in D.items():
        d=deck[:];r=[None]
        for i in range(1,len(row)):
            x=heads[0] if i==1 else rng.choice(heads)
            r.append(d[x]);d[x],d[82]=d[82],d[x]
            j=(x+41)%82;d[x],d[j]=d[j],d[x]
            d[:82]=d[s:82]+d[:s]
            if i==1:initial={v:t for t,v in enumerate(d[:82])}
            else:edges.append(((k,i),groups.setdefault(x,(k,i))))
        rows[k]=r
    v=test(trace(rows),edges,s%2,(initial,heads))
    assert 'cost'in v
    return hashlib.sha256(bytes(deck+heads+[s])).hexdigest()
if __name__=='__main__':
    tests=[ctrl(s)for s in (1,2,27,54)]
    X,H=residues(T,ties)
    for p in (0,1):
        for x,y in itertools.combinations(X,2):
            if X[x]!=X[y]:continue
            groups=defaultdict(dict);seen=Counter()
            for u,t in T.items():
                k,i=u
                if t in (x,y):
                    r=(X[t]-i)%41
                    groups[r][(int(t==y)+seen[k]+i*p)%2]=u;seen[k]+=1
            print(p,x,y,{r:v for r,v in groups.items()if len(v)>1})
    results=[test(T,ties,p)for p in (0,1)]
    paths=[C,file,src]+[src.with_name(x+'.py')for x in ('branch_min','branch_phase','hold_class','hold2_pivot','hold2_offset')]
    src.with_suffix('.json').write_text(json.dumps(dict(scope='raw zero-based header-inclusive [1,end), common reset, exposed',tests=tests,results=results,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in paths}),indent=2))
