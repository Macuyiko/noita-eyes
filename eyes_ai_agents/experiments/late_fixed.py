from late_common import *
Q=Path(__file__)
def trial(job):
    start,events,cap,stop,seed=job
    rng=random.Random(seed)
    m=rng.sample(range(83),83)
    R={k:[m[c] for c in r[:len(r) if k in ('W1','E2') else stop]] for k,r in D.items()}
    sched={k:[] for k in R}
    for k,i in events:sched[k].append(i)
    edges=base+[(g[0],x) for i,g in cells.items() for x in g[1:]]
    eq=defaultdict(list);obs={};head=defaultdict(list);links=[]
    for k,row in R.items():
        a=0;hist=()
        for i,c in enumerate(row):
            if i<start:continue
            u=hist if a else (-1,)
            x=u,c
            obs[k,i]=x,i-a
            head[x].append((i-a,(k,i) in events))
            eq[x]
            if (k,i) in events:
                hist=hist+(i,);link=(u,hist,i-a)
                if link not in links:links.append(link)
                a=i+1
    for u,v in edges:
        x,i=obs[u];y,j=obs[v]
        eq[x].append((y,j-i));eq[y].append((x,i-j))
    seen=set();groups=[]
    for x in eq:
        if x in seen:continue
        pos={x:0};q=[x]
        for y in q:
            for z,d in eq[y]:
                h=(pos[y]+d)%83
                if z not in pos:pos[z]=h;q.append(z)
                if pos[z]!=h:return dict(status='local')
        seen.update(q)
        opts=[]
        for a in range(83):
            hh=[((pos[y]+a-i)%83,b) for y in q for i,b in head[y]]
            if any((v==0)!=b for v,b in hh):continue
            H=set(v for v,b in hh)
            if any(v and v-1 in H for v in H):continue
            opts.append(({y:(h+a)%83 for y,h in pos.items()},H))
        if not opts:return dict(status='local')
        groups.append(opts)
    with Cadical195() as solver:
        top=83
        def amo(v):
            nonlocal top
            if len(v)<2:return
            f=CardEnc.atmost(v,1,top_id=top)
            solver.append_formula(f.clauses);top=f.nv
        for i in range(1,83):solver.add_clause([-i,-i-1])
        enc=CardEnc.atmost(list(range(1,84)),37,top_id=top,encoding=EncType.cardnetwrk)
        top=enc.nv;solver.append_formula(enc.clauses)
        slots=defaultdict(list);options={};places=defaultdict(dict)
        for opts in groups:
            vv=[]
            for pos,H in opts:
                top+=1;v=top;vv.append(v);options[v]=pos
                for h in H:solver.add_clause([-v,h+1])
                for (u,c),h in pos.items():
                    slots[u,h].append(v);places[u,c][h]=v
            solver.add_clause(vv);amo(vv)
        for v in slots.values():amo(v)
        move={}
        for i in range(83):
            for j in range(83):
                top+=1;move[i,j]=top
                if i==0:solver.add_clause([-top,-j-1])
        for i in range(83):
            for a in ([move[i,j] for j in range(83)],[move[j,i] for j in range(83)]):
                amo(a);solver.add_clause(a)
        # Force intermediate positions on paths between two observed labels.
        adj=defaultdict(list)
        for l,r,t in links:adj[l].append(r);adj[r].append(l)
        for c in range(83):
            live=set(adj)
            while True:
                removed={u for u in live if not places[u,c] and len(set(adj[u])&live)<=1}
                if not removed:break
                live-=removed
            for u in sorted(live):
                if places[u,c]:continue
                for h in range(83):
                    top+=1;places[u,c][h]=top;slots[u,h].append(top)
                a=list(places[u,c].values());amo(a);solver.add_clause(a)
        for v in slots.values():amo(v)
        def flag(opts):
            nonlocal top
            top+=1
            for v in opts:solver.add_clause([-v,top])
            return top
        for l,r,t in links:
            for a,b,pi in [(l,r,True),(r,l,False)]:
                extra=[flag([places[a,c][h] for c in range(83) if h in places[a,c] and not places[b,c]]) for h in range(83)]
                used=[flag(slots[b,h]) for h in range(83)]
                for i in range(83):
                    for j in range(83):
                        mv=move[(i-t)%83,j] if pi else move[(j-t)%83,i]
                        solver.add_clause([-extra[i],-used[j],-mv])
        for l,r,t in links:
            for c in range(83):
                for i,x in places[l,c].items():
                    for j,y in places[r,c].items():solver.add_clause([-x,-y,move[(i-t)%83,j]])
        for it in range(120):
            if solver.accum_stats()['conflicts']>=cap:return dict(status='cap')
            solver.conf_budget(max(1,cap-solver.accum_stats()['conflicts']))
            sat=solver.solve_limited()
            out=dict(events=events,start=start,status=str(sat),stats=solver.accum_stats(),round=it)
            if not sat:return out
            model=set(solver.get_model())
            pp=[next(j for j in range(83) if move[i,j] in model) for i in range(83)]
            traces={(-1,):[(i,[]) for i in range(83)]}
            for l,r,t in links:
                traces[r]=[(None,None)]*83
                for i,(orig,path) in enumerate(traces[l]):
                    h=(i-t)%83
                    traces[r][pp[h]]=orig,path+[move[h,pp[h]]]
            bad=False;claims=[]
            for v,pos in options.items():
                if v not in model:continue
                for (u,c),h in pos.items():
                    i,path=traces[u][h]
                    for j,d,p in claims:
                        if (i==j)!=(c==d):
                            solver.add_clause([-x for x in set(p+path+[v])]);bad=True
                    claims.append((i,c,path+[v]))
            if bad:continue
            used={i:c for i,c,p in claims}
            free=iter(sorted(set(range(83))-set(used.values())))
            deck=[used[i] if i in used else next(free) for i in range(83)]
            M={};hits=[]
            for k,row in R.items():
                st=deck[start:]+deck[:start]
                for i in range(start,len(row)):
                    h=M[k,i]=st.index(row[i])
                    if h==0:hits.append((k,i))
                    st=st[1:]+st[:1] if h else [st[pp.index(j)] for j in range(83)]
            H=set(M.values())
            assert set(hits)==set(events) and len(H)<=37 and all((h-1 if h else pp[0]) not in H for h in H)
            assert all(M[u]==M[v] for u,v in edges)
            key=[[m.index(c) for c in deck[start:]+deck[:start]],pp,sorted(H)]
            out.update(key=key,sha=sha(json.dumps(key).encode()))
            return out
        return dict(events=events,start=start,status='limit')
def main():
    rec=[]
    with ProcessPoolExecutor(8) as ex:
        for stop in (12,15,25):
            jobs=[]
            for w in (None,9,10,11):
                for seed in range(2176,2179):
                    events=[('E2',67),('W1',25),('W1',60),('W3',6)]+[(k,7) for k in ('E3','W4','E4','E5')]
                    if w:events.append(('W2',w))
                    jobs.append((0,tuple(events),50000,stop,seed))
            for job,r in zip(jobs,ex.map(trial,jobs)):
                print(stop,job[1][-1],job[-1],r['status'],r.get('round'),r.get('stats',{}).get('conflicts'),flush=True)
                r['job']=job;rec.append(r)
            Q.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (Q,P,C,Q.with_name('late_full.py'),Q.with_name('column_orbit.py'),Q.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive. W1 and E2 [start,end), others [start,stop). Job start events cap stop seed',results=rec))+'\n')
            if not any('key' in x for x in rec[-12:]):break
if __name__=='__main__':main()

