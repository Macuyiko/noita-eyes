from lag_pair import *
Q=Path(__file__)
def assemble(d,K,seed):
    rng=random.Random(seed)
    g,P,maps,root,groups=lattice(d)
    R={v:[x.index(i)for i in range(N)]for v,x in maps.items()}
    extras=[];required={k:set()for k in groups}
    for v,q in groups.items():
        seen={}
        for x in q:
            if x not in g:continue
            c=R[x][d[x[0]][x[1]]]
            if c in seen:extras.append((seen[c],x))
            seen[c]=x;required[v].add(c)
    gs=group(g,[(x,y)for x,y in g.items()]+extras)
    edges=list(set((gs.get(step(v,-1)),gs[v])for v in g))
    vs=list(sorted(set(gs.values())))
    adj=defaultdict(list);neigh=defaultdict(set)
    for i,(a,b)in enumerate(edges):
        adj[a].append(i);adj[b].append(i)
    for q in groups.values():
        u={gs[x] for x in q if x in gs}
        for v in u:neigh[v].update(u-{v})
    paint={None:-1};occupied=set()
    for attempt in range(50):
        rng.shuffle(vs);vs.sort(key=lambda v:len(adj[v])+len(neigh[v]),reverse=True)
        paint={None:-1};occupied=set()
        for v in vs:
            color=list(range(K));rng.shuffle(color)
            for h in color:
                if any(paint.get(u)==h for u in neigh[v]):continue
                paint[v]=h
                z=[(paint[a],paint[b])for i in adj[v]for a,b in [edges[i]]if a in paint and b in paint]
                if not occupied.intersection(z)and len(z)==len(set(z)):
                    occupied.update(z);break
            else:break
        else:break
    else:raise ValueError('color')
    print('colors',len(occupied),flush=True)
    links=defaultdict(dict)
    for x in root:
        y=step(x)
        if y not in root:continue
        for a,b in ((x,y),(y,x)):
            T=[R[b][c] for c in maps[a]]
            assert links[root[a]].setdefault(root[b],T)==T
    # find H sets. At a conflict replace a free value by a less occupied value
    vals={};scores={}
    for v in groups:
        vals[v]=required[v]|set(rng.sample(sorted(set(range(N))-required[v]),K-len(required[v])))
        scores[v]=[0]*N
    for v in groups:
        for u,T in links[v].items():
            for c in vals[v]:scores[u][T[c]]+=1
    def loss(v):return sum(scores[v][c]for c in vals[v])
    pool=list(groups)
    for epoch in range(2000):
        rng.shuffle(pool);count=0
        for v in pool:
            if not loss(v):continue
            count+=1
            q=scores[v];add=[i for i in range(N)if i not in vals[v]]
            drop=list(vals[v]-required[v])
            rng.shuffle(add);rng.shuffle(drop)
            add.sort(key=q.__getitem__);drop.sort(key=q.__getitem__,reverse=True)
            for a,b in zip(add,drop):
                if q[b]<q[a]and rng.random()>0.05:break
                if q[b]==q[a]and rng.random()>0.5:break
                vals[v].remove(b);vals[v].add(a)
                for u,T in links[v].items():
                    scores[u][T[b]]-=1;scores[u][T[a]]+=1
        if not count:break
        if epoch in [10,100,500,1999]:print('sets',epoch,sum(loss(x)for x in groups)//2,count,flush=True)
    else:raise ValueError('sets')
    heads={}
    for v,q in groups.items():
        row=[None]*K
        for x in q:
            if x in g:row[paint[gs[x]]]=R[x][d[x[0]][x[1]]]
        rest=list(vals[v]-set(row));rng.shuffle(rest)
        for j,h in enumerate(row):
            if h is None:row[j]=rest.pop()
        for x in q:heads[x]=[maps[x][c]for c in row]
    deck={}
    for x in root:
        if step(x)not in root:continue
        a=heads[x]+heads[step(x)]
        assert len(set(a))==2*K
        deck[x]=a+sorted(set(range(N))-set(a),key=R[x].__getitem__)
    actions={}
    for x in g:
        pair=str(paint[gs.get(step(x,-1))])+','+str(paint[gs[x]])
        move=[deck[step(x)].index(c)for c in deck[x]]
        if actions.setdefault(pair,move)!=move:raise ValueError(('move',x,pair))
    assert len({tuple(deck[k,1])for k in d})==1
    return dict(deck=deck['W1',1],moves=actions,K=K)
if __name__=='__main__':
    key=assemble(D,37,2231)
    Q.with_suffix('.json').write_text(json.dumps(key))
