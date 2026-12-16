import risk_screen as S
from column_orbit import *
V=Path(__file__)
def read(name):return json.loads(V.with_name(name+'.json').read_bytes())['results']
def check(key,ev,limit):
    root,p,H=key
    assert sorted(root)==sorted(p)==list(range(83)) and len(H)<=37 and 0 in H
    assert sum((h-1 if h else p[0]) in H for h in H)<=limit
    m={};events=[]
    for k in S.R:
        rank=[root.index(i) for i in range(83)]
        for t,c in enumerate(D[k]):
            h=m[k,t]=rank[c]
            assert h in H
            if h==0:events.append((k,t))
            rank=[p[x] if not h else (x-1)%83 for x in rank]
    assert sorted(events)==sorted(ev)
    assert all(m[u]==m[v] for u,v,d in fixed)
    assert all(len({m[x] for x in g})==1 for g in cells.values())
    g=S.preliminary(ev,0)
    assert g and max(len(a) for _,_,a in g)<=limit
    return m
for r in read('late_verify')[-3:]:check(r['key'],[(k,t) for k,t in r['job'][1] if k in S.R],0)
for r in read('risk_one'):
    if 'key'in r:check(r['key'],[tuple(r['event'])],r['limit'])
for r in read('risk_open'):
    if 'key' not in r['result']:continue
    ev=list(map(tuple,r['events']))
    m=check(r['result']['key'],ev,1)
    assert m['E2',27]==m['E2',33] and m['W1',28]==m['E2',29]
    a,p,H=r['result']['key']
    for k,t in r['result']['first'].items():
        b=a[:]
        for j,c in enumerate(D[k]):
            h=b.index(c)
            assert h in H
            if h==0:break
            b=b[1:]+b[:1]
        else:j=len(D[k])
        assert t==j
rng=random.Random(2189)
plant=[]
for r in read('risk_one'):
    if 'key' not in r or r['limit']!=37:continue
    k,t=r['event']
    for _ in range(4):
        root=list(range(83));rng.shuffle(root)
        post=list(range(83));rng.shuffle(post)
        a,p,H=r['key']
        rows={}
        for l in S.R:
            rows[l]=[]
            b=a[:];q=root[:]
            for i,c in enumerate(D[l]):
                h=b.index(c);rows[l].append(q[h])
                if h==0:q=post[:];b=[b[p.index(z)] for z in range(83)]
                else:b=b[1:]+b[:1];q=q[1:]+q[:1]
        old=S.R;S.R=rows
        g=S.preliminary([(k,t)],0)
        assert g and max(len(x) for _,_,x in g)<=len(r['bad'])+1
        S.R=old;plant.append(sha(json.dumps(rows).encode()))
print('controls',len(plant))
V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,Path(S.__file__),*[V.with_name(n+'.json') for n in ('late_verify','risk_one','risk_open')])},coordinates='raw W1 E2 full, replay and screening controls only',seed=2189,plants=plant))+'\n')
