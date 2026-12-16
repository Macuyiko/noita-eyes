from seed_links import *
from pair_seed_calendar import rng
Z=Path(__file__)
def fit(p):
    tr=dict(W1=60,E2=63)
    def h(u,x):
        k,t=u;a=tr[k]
        return (x-t if t<=a else p[(x-a)%83]+a+1-t)%83
    def inv(u,y):
        k,t=u;a=tr[k]
        return (y+t if t<=a else p.index((y+t-a-1)%83)+a)%83
    occurrences=[[] for _ in range(83)]
    for k in tr:
        for i,c in enumerate(D[k]):occurrences[c].append((k,i))
    domains=[{x for x in range(83) if all((h(u,x)==0)==(tr[u[0]]==u[1]) for u in us)} for us in occurrences]
    edges=[(u,v) for u,v,d in fixed]
    groups=[]
    for group in components([(get(u),get(v)) for u,v in edges]):
        options=[]
        for x in range(83):
            r={min(group):x}
            for _ in group:
                for u,v in edges:
                    if get(u) in r:r.setdefault(get(v),inv(v,h(u,r[get(u)])))
                    if get(v) in r:r.setdefault(get(u),inv(u,h(v,r[get(v)])))
            if len(set(r.values()))==len(group) and all(t in domains[c] for c,t in r.items()) and all(h(u,r[get(u)])==h(v,r[get(v)]) for u,v in edges if get(u) in r):options.append(r)
        groups.append(options)
    groups.sort(key=len)
    def fill(r):
        deck={t:c for c,t in r.items()}
        def place(c,seen):
            for x in sorted(domains[c]):
                if x in seen or deck.get(x) in r:continue
                seen.add(x)
                if x not in deck or place(deck[x],seen):
                    deck[x]=c
                    return True
            return False
        if all(place(c,set()) for c in range(83) if c not in r):return list(map(deck.get,range(83)))
    def search(i,r):
        if i==len(groups):return fill(r)
        for option in groups[i]:
            if set(option.values()).isdisjoint(r.values()):
                result=search(i+1,r|option)
                if result:return result
    root=search(0,{})
    if not root:return
    assert sorted(root)==list(range(83))
    heads={}
    for k,a in tr.items():
        b=root[:]
        for t,c in enumerate(D[k]):
            x=heads[k,t]=b.index(c)
            assert (x==0)==(t==a)
            b=b[1:]+b[:1] if x else [b[p.index(j)] for j in range(83)]
    assert all(heads[u]==heads[v] for u,v in edges)
    return dict(root=root,P=p,distinct=len(set(heads.values())),options=list(map(len,groups)))
results=[]
for order in [range(82,0,-1),range(1,83)]:
    p=list(range(83))
    for i,v in zip(order,rng(1792547164)):
        j=v%(i+1);p[i],p[j]=p[j],p[i]
    for q in [p,list(map(p.index,range(83)))]:
        key=fit(q)
        print(key and (key['distinct'],key['options']),flush=True)
        results.append(key)
files=[C,V,Z,V.with_name('fresh_clock.py'),V.with_name('column_orbit.py'),V.with_name('pair_seed_calendar.py')]
Z.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f.read_bytes()) for f in files},coordinates='W1 E2 full raw0, 60 and 63, 47 fixed ties',seed=1792547164,results=results,keysha=sha(json.dumps(results).encode())))+'\n')
