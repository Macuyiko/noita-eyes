from late_common import *
Q=Path(__file__)
def trial(job):
    start,events,cap,stop,mode=job
    data={k:r[:] for k,r in D.items()}
    keys=json.loads(Q.with_name("late_audit.json").read_bytes())["results"]
    key=next(r["key"] for r in keys if r["start"]==start and tuple(map(tuple,r["events"]))==events)
    if mode=="plant":
        rng=random.Random(2176)
        root,shift,heads=key
        for k,r in data.items():
            if k in ("W1","E2"):continue
            st=root[:]
            for t in range(start,stop):
                h=rng.choice(heads+[0]*3)
                r[t]=st[h];st=st[1:]+st[:1] if h else [st[shift.index(j)] for j in range(83)]
    if mode.startswith("rename"):
        m=random.Random(int(mode[6:] or 2176)).sample(range(83),83)
        data={k:[m[c] for c in r] for k,r in data.items()}
    R={k:data[k] for k in ("W1","E2")}
    edges=base+[(g[0],x) for i,g in cells.items() for x in g[1:]]
    eq=defaultdict(list);obs={};head=defaultdict(list);links=[]
    for k,row in R.items():
        a=0
        for i,c in enumerate(row):
            if i<start:continue
            u=(k,a) if a else ('root',0)
            x=u,c
            obs[k,i]=x,i-a
            head[x].append((i-a,(k,i) in events))
            eq[x]
            if (k,i) in events:
                links.append((u,(k,i+1),i-a));a=i+1
    extra_rows={k:r[start:stop] for k,r in data.items() if k not in R}
    for r in extra_rows.values():
        for c in r:eq[('root',0),c]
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
                assert pos[z]==h
        seen.update(q)
        opts=[]
        for a in range(83):
            hh=[((pos[y]+a-i)%83,b) for y in q for i,b in head[y]]
            if any((v==0)!=b for v,b in hh):continue
            H=set(v for v,b in hh)
            if any(v and v-1 in H for v in H):continue
            opts.append(({y:(h+a)%83 for y,h in pos.items()},H))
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
        # Before the first special read, the queried slot depends on one rank.
        bit={};nodes=[]
        for r in extra_rows.values():
            path=()
            for t,c in enumerate(r,start):
                nxt=path+(c,)
                if nxt not in bit:
                    top+=1;bit[nxt]=top
                    prior=[bit[nxt[:j]] for j in range(1,len(nxt))]
                    nodes.append((t,c,prior,top))
                    for h,v in places[('root',0),c].items():
                        j=(h-t)%83
                        solver.add_clause(prior+[-v,j+1])
                        solver.add_clause(prior+[-v,top if j==0 else -top])
                path=nxt
        if mode=='plant':
            for j,c in enumerate(root):
                if not places[("root",0),c]:continue
                solver.add_clause([places[('root',0),c][(j+start)%83]])
            for i,j in enumerate(shift):solver.add_clause([move[i,j]])
        if mode.startswith('rename') and len(mode)>6:
            warm=next(r['key'] for r in json.loads(Q.with_name('late_extend.json').read_bytes())['results'] if r['job'][-1]=='rename' and 'key'in r)
            orig=random.Random(2176).sample(range(83),83)
            pins=[move[i,j] for i,j in enumerate(warm[1])]
            pins.extend(1+h for h in warm[2])
            for i,c in enumerate(warm[0]):
                v=places[('root',0),m[orig.index(c)]].get((i+start)%83)
                if v:pins.append(v)
            solver.set_phases(pins)
        for it in range(600):
            if solver.accum_stats()['conflicts']>=cap:return dict(status='cap',stats=solver.accum_stats())
            solver.conf_budget(max(1,cap-solver.accum_stats()['conflicts']))
            sat=solver.solve_limited()
            out=dict(events=events,start=start,status=str(sat),stats=solver.accum_stats(),round=it)
            if not sat:return out
            model=set(solver.get_model())
            pp=[next(j for j in range(83) if move[i,j] in model) for i in range(83)]
            traces={('root',0):[(i,[]) for i in range(83)]}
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
            ranks={c:(h,v) for v,p in options.items() if v in model for (u,c),h in p.items() if u==('root',0)}
            for t,c,prior,b in nodes:
                if not any(x in model for x in prior):continue
                h,v=ranks[c]
                h=(h-start)%83
                clause=[-v]
                for x in prior:
                    if x in model:
                        clause.extend([-x,-move[h,pp[h]]]);h=pp[h]
                    else:
                        clause.append(x);h=(h-1)%83
                if h+1 not in model:
                    solver.add_clause(clause+[h+1]);bad=True
                if (b in model)!=(h==0):
                    solver.add_clause(clause+[b if h==0 else -b]);bad=True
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
            ext={}
            for k,row in data.items():
                if k in R:continue
                st=deck[start:]+deck[:start];ext[k]=[]
                for i in range(start,stop):
                    h=st.index(row[i]);H.add(h)
                    if h==0:ext[k].append(i)
                    st=st[1:]+st[:1] if h else [st[pp.index(j)] for j in range(83)]
            assert len(H)<=37 and all((h-1 if h else pp[0]) not in H for h in H)
            out['extra']=ext
            key=[deck[start:]+deck[:start],pp,sorted(H)]
            out.update(key=key,sha=sha(json.dumps(key).encode()))
            return out
        return dict(events=events,start=start,status='limit')


def main():
    keys=json.loads(Q.with_name('late_audit.json').read_bytes())['results']
    schedules=[(x['start'],tuple(map(tuple,x['events']))) for x in keys if 'key' in x]
    rec=[]
    with ProcessPoolExecutor(8) as ex:
        for stop in (12,25):
            jobs=[(s,e,50000,stop,m) for s,e in schedules for m in ['plant','target','rename','rename2177','rename2178','rename2179']]
            for job,r in zip(jobs,ex.map(trial,jobs)):
                print(stop,job[0],job[1][0],job[-1],r['status'],r.get('round'),r.get('stats',{}).get('conflicts'),flush=True)
                r['job']=job;rec.append(r)
                if job[-1]=='plant':assert 'key' in r
            Q.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (Q,P,C,Q.with_name('late_audit.json'),Q.with_name('late_extend.json'),Q.with_name('late_full.py'),Q.with_name('column_orbit.py'),Q.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive. W1 and E2 [start,end), others [start,stop). Job start events cap stop mode',results=rec))+'\n')
if __name__=='__main__':main()

