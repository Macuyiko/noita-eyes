from clip_pool import *
J=Path(__file__)
def full(rows,r,table,forced,limit=8000):
    clauses=[]
    def single(L):
        clauses.append(L)
        clauses.extend([-a,-b] for a,b in itertools.combinations(L,2))
    def tab(i,j):return 3*i+j+1
    for h in range(82):
        single([tab(h,j) for j in range(3 if h>=2 else 2)])
        if h in table:clauses.append([tab(h,table[h])])
    free=sorted(set(range(83))-r.keys())
    places=sorted(set(range(83))-set(r.values()))
    var={(x,v):300+i*len(places)+j for i,x in enumerate(free) for j,v in enumerate(places)}
    for x in free:single([var[x,v] for v in places])
    for v in places:single([var[x,v] for x in free])
    cur=300+len(var)
    def rules(prefix,dx,prev,new):
        for p in range(3):
            v=(dx+p)%83;h=v-int(v>p)
            for j in range(3 if h>=2 else 2):
                q=j+int(v>p)-int(h>=2)
                yield prefix+[-(prev+p),-tab(h,j),new+q]
    unknown=[]
    for k,row in rows.items():
        end=max([i for a,i in forced if k==a],default=1)
        assert row[1]==66
        prev=tab(0,0)
        for t in range(2,end+1):
            cur+=3;single([cur,cur+1,cur+2])
            if (k,t) in forced:clauses.append([cur+forced[k,t]])
            x,y=row[t-1:t+1]
            if x in r and y in r:
                clauses.extend(rules([],r[y]-r[x],prev,cur))
            elif x in r or y in r:
                for v in places:
                    dx=v-r[x] if x in r else r[y]-v
                    clauses.extend(rules([-var[y if x in r else x,v]],dx,prev,cur))
            else:unknown.append((x,y,prev,cur))
            prev=cur
    added=set()
    with Solver(name='cadical195',bootstrap_with=clauses) as solver:
        for iteration in range(301):
            budget=limit-solver.accum_stats()['conflicts']
            if budget<=0:break
            solver.conf_budget(budget)
            ok=solver.solve_limited()
            if not ok:return dict(status='cap' if ok is None else 'unsat',rounds=iteration)
            chosen=set(solver.get_model())
            rank=r|{x:v for (x,v),a in var.items() if a in chosen}
            vals=[next(j for j in range(3) if tab(h,j) in chosen) for h in range(82)]
            stale=False
            for x,y,prev,new in unknown:
                a,b=rank[x],rank[y]
                if (prev,a,b) in added:continue
                p=next(j for j in range(3) if prev+j in chosen)
                v=(b-a+p)%83;h=v-int(v>p)
                q=vals[h]+int(v>p)-int(h>=2)
                if new+q in chosen:continue
                stale=True;added.add((prev,a,b))
                for clause in rules([-var[x,a],-var[y,b]],b-a,prev,new):solver.add_clause(clause)
            if not stale:
                circ=sorted(range(83),key=lambda x:(rank[x]-rank[66])%83)
                return dict(status='fit',rounds=iteration,circle=circ,turns=[(h+int(h>=2)-v)%83 for h,v in enumerate(vals)])
        return dict(status='cap',rounds=iteration)
def replay(rows,edges,key):
    circle=key['circle'];turns=key['turns']
    assert sorted(circle)==list(range(83))
    heads={};states=set()
    for k,row in rows.items():
        origin=0
        for t in range(1,len(row)):
            vis=circle[origin:]+circle[:origin];vis.remove(row[t-1])
            h=vis.index(row[t]);heads[k,t]=h
            origin=(origin+turns[h])%83
            states.add((circle.index(row[t])-origin)%83)
    assert states<=set(range(3))
    assert all(heads[a]==heads[b] for a,b,*_ in edges)
    return dict(K=len(set(heads.values())),states=sorted(states))
def job(i,x,args):
    result=full(data,*unpack(args,x))
    if result['status']=='fit':result.update(replay(data,es,result))
    return dict(id=i,**result)
if __name__=='__main__':
    args=problem(data,es)
    t=time.monotonic();out=[]
    for i,x in enumerate(np.load(B.with_suffix('.npy'))):
        r=job(i,x,args);out.append(r)
        if i%10==0 or r['status']=='fit':
            print(i,Counter(v['status'] for v in out),round(time.monotonic()-t,1),flush=True)
            J.with_suffix('.json').write_text(json.dumps(out))
        if time.monotonic()-t>90:break
    J.with_suffix('.json').write_text(json.dumps(out))
