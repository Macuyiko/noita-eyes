from late_two import *
from entry_key import match
Q=Path(__file__)
def trial(events):
    edges=base+[(g[0],x) for i,g in cells.items() for x in g[1:]]
    eq=defaultdict(list);obs={};head=defaultdict(list)
    for k,row in R.items():
        a=0
        for i,c in enumerate(row):
            x=k,int(a>0),c
            obs[k,i]=x,i-a
            head[x].append((i-a,(k,i) in events))
            eq[x]
            if (k,i) in events:a=i+1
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
                for (k,s,c),h in pos.items():
                    i=h if s else (h-dict(events)[k])%83
                    slots[k,s,i].append(v)
                    places[k,s,c][i]=v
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
        # Shared labels must follow move. Positions occupied by other labels
        # on only one side cannot meet another occupied position.
        for k,r in R.items():
            for c in set(r):
                l,b=places[k,0,c],places[k,1,c]
                if not l or not b:continue
                for i,x in l.items():
                    for j,y in b.items():solver.add_clause([-x,-y,move[i,j]])
        for it in range(80):
            solver.conf_budget(30000)
            sat=solver.solve_limited()
            out=dict(events=events,status=str(sat),stats=solver.accum_stats(),round=it)
            if not sat:return out
            model=set(solver.get_model())
            pp=[next(j for j in range(83) if move[i,j] in model) for i in range(83)]
            bad=False;decks={}
            for k,t in events:
                z={};chosen={}
                for v,pos in options.items():
                    if v not in model:continue
                    for (l,s,c),h in pos.items():
                        if k!=l:continue
                        i=pp.index(h) if s else (h-t)%83
                        if i in z and z[i]!=c:
                            solver.add_clause([-v,-chosen[i],-move[i,pp[i]]])
                            bad=True
                        z[i]=c;chosen[i]=v
                free=iter(sorted(set(range(83))-set(z.values())))
                decks[k]=[z[i] if i in z else next(free) for i in range(83)]
            if bad:continue
            M={};hits=[];roots={}
            for k,t in events:
                st=roots[k]=decks[k][-t%83:]+decks[k][:-t%83]
                assert len(set(st))==83
                for i,c in enumerate(R[k]):
                    h=M[k,i]=st.index(c)
                    if h==0:hits.append((k,i))
                    st=st[1:]+st[:1] if h else [st[pp.index(j)] for j in range(83)]
            H=set(M.values())
            assert hits==list(events) and len(H)<=37 and all((h-1 if h else pp[0]) not in H for h in H)
            assert all(M[u]==M[v] for u,v in edges)
            key=[roots,pp,sorted(H)]
            out.update(key=key,sha=sha(json.dumps(key).encode()))
            return out
        return dict(events=events,status='limit')
if __name__=='__main__':
    cases=set(tuple(sorted((('W1',t),(k,i)),reverse=True)) for t in [*range(59,69),*range(89,99)] for k,r in R.items() for i in range(len(r)) if (k,i)!=('W1',t))
    jobs=sorted(e for e in cases if preliminary(e))
    print(len(cases),len(jobs),flush=True)
    with ProcessPoolExecutor(6) as ex:
        rec=[]
        for r in ex.map(trial,jobs):
            print(r['events'],r['status'],r.get('round'),flush=True);rec.append(r)
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (Q,P,C,Q.with_name('late_two.py'),Q.with_name('late_full.py'),Q.with_name('column_orbit.py'),Q.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive, W1 E2 full, intact i W1 i and i+30 E2 i+5 and i+40',count=len(cases),results=rec))+'\n')
