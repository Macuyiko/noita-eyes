from lag_slot import *
f=Path(__file__)
def encode(S,T,kind='four',plant=False,cap=10000,exact_deck=False):
    # row map origin slot -> destination. Right rotation. Common raw25.
    sol=Solver(name='cadical195');add=sol.add_clause;pool=IDPool()
    def exact(n):
        q=[pool.id()for _ in range(n)]
        add(q)
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
        return q
    def bits():return [pool.id()for _ in range(7)]
    def val(c):return [1 if (c>>i)&1 else -1 for i in range(7)]
    root=[bits()for _ in range(83)]
    cards=[exact(83)for _ in range(83)]
    for h in range(83):
        add([r[h]for r in cards])
        for c in range(83):
            for i,b in enumerate(val(c)):add([-cards[h][c],root[h][i]*b])
    span=25 if kind=='four' else 7
    end={'W1':62+span,'E2':72+span if kind=='four' else 28}
    common=[exact(37)for i in range(span)]
    last=exact(37);pp={};rng=random.Random(2238+S*37+T)
    seeddeck=rng.sample(range(83),83);hint={};rows={}
    for k,j in [('W1',32),('E2',37)]:
        a=root;p=last
        pp[k]={24:p};r=D[k][:];deck=seeddeck[:]
        hint.setdefault(p[0],rng.randrange(37))
        for t in range(25,end[k]):
            index=(t-j)%(30 if k=='W1'else 35)
            h=common[index]if t>=j and index<span else exact(37)
            pp[k][t]=h
            if plant:
                u=hint.setdefault(h[0],rng.randrange(37)if index else T)
                r[t]=deck[u]
                if u==T:
                    prev=hint[p[0]];deck[prev],deck[u]=deck[u],deck[prev]
                deck=deck[-S:]+deck[:-S]
            c=r[t];b=a[:]
            if not exact_deck:p=h;continue
            for l,u in enumerate(h):
                for z,w in zip(a[l],val(c)):add([-u,z*w])
                b[l]=bits()
                for z,w,m in zip(a[l],b[l],val(c)):
                    add([h[T],-z,w]);add([h[T],z,-w])
                    add([-h[T],-p[l],w*m])
                    if l!=T:
                        add([p[l],-z,w]);add([p[l],z,-w])
            for l in range(37):
                for z,w in zip(a[l],b[T]):
                    add([-h[T],-p[l],-z,w]);add([-h[T],-p[l],z,-w])
            if c not in r[25:t] and t-25<83:add([-h[T],cards[((25-t)*S+T)%83][c]])
            a=b[-S:]+b[:-S];p=h
        rows[k]=r
        seq=pp[k];seen={}
        for t in range(25,end[k]):
            c=r[t];i=seen.get(c,24);seen[c]=t
            redirect={(T+(t-j)*S)%83:j for j in range(i+1,t)}
            for h,z in enumerate(seq[t]):
                q=(h-(t-i)*S)%83
                j=redirect.get(h)
                clause=[-z]+([seq[j][T]] if j else [])
                if i==24:add(clause+[cards[(q+S)%83][c]])
                else:
                    add(clause+[seq[i][T]]+([seq[i][q]]if q<37 else []))
                    add(clause+[-seq[i][T]]+([seq[i-1][q]]if q<37 else []))
                if j:
                    old={(T+(j-l)*S)%83:l for l in range(i+1,j)}
                    for g,y in enumerate(seq[j-1]):
                        e=(g-(j-i)*S)%83
                        pre=[-z,-seq[j][T],-y]+([seq[old[g]][T]] if g in old else [])
                        if i==24:add(pre+[cards[(e+S)%83][c]])
                        else:
                            add(pre+[seq[i][T]]+([seq[i][e]]if e<37 else []))
                            add(pre+[-seq[i][T]]+([seq[i-1][e]]if e<37 else []))
    if not plant:
        w,e=pp['W1'],pp['E2']
        add([w[25][T],e[25][T]]);add([-w[25][T],-e[25][T]])
        add([w[32][T]])
        for t,src,d in [(31,30,2),(61,59,3)]:
            for i in range(37):
                for use in [0,1]:
                    g=(i+d*S)%83
                    add([(-1 if use else 1)*w[src][T],-w[src-use][i]]+([w[t][g]]if g<37 else []))
        for k,r in [('W1',3),('E2',2)]:
            v=pp[k]
            for i in range(37):
                if i==T:continue
                h=(i+r*S)%83
                add([v[25][T],-last[i]]+([v[25+r][h]]if h<37 else []))
            h=(T+r*S)%83
            add([-v[25][T]]+([v[25+r][h]]if h<37 else []))
    if plant:
        for i,c in enumerate(seeddeck):add([cards[i][c]])
    sol.conf_budget(cap);q=sol.solve_limited()
    out=dict(s=S,t=T,kind=kind,plant=plant,status=str(q),conflicts=sol.accum_stats()['conflicts'])
    if q and exact_deck:
        m=set(sol.get_model())
        def chosen(q):return next(i for i,v in enumerate(q)if v in m)
        start=[chosen(r)for r in cards]
        inputs={k:[chosen(v)for v in seq.values()]for k,seq in pp.items()}
        for k,r in inputs.items():
            a=start[:]
            for i,(p,h)in enumerate(zip(r,r[1:]),25):
                assert a[h]==rows[k][i]
                if h==T:a[p],a[h]=a[h],a[p]
                a=a[-S:]+a[:-S]
        if not plant:out.update(deck=start,inputs=inputs)
    sol.delete()
    return out
def job(args):return encode(*args)
if __name__=='__main__':
    from collections import Counter
    with ProcessPoolExecutor(max_workers=8)as ex:
        for k in ('four',):
            args=[(s,t,k,True)for s in (37,38,39)for t in (0,15,36)]+[(s,t,k,False)for s in (37,38,39)for t in range(37)]
            data=list(ex.map(job,args))
            print(k,Counter((q['plant'],q['s'],q['status']) for q in data),flush=True)
            f.with_name('lag_track_'+k+'.json').write_text(json.dumps(data))
