from branch_pair import *
B=Path(__file__)
J=B.with_name('branch_match.json')
obj=json.loads(J.read_text());w=obj['charts'];o=obj['fit']
pairs=list(zip(obj['path'][::2],obj['path'][1::2]))
assert decode([A,H]+w,D)==o
replay(o,D)
assert len(set(itertools.chain(*o['inputs'].values())))==37
assert len(set(map(tuple,o['key']['actions'].values())))==5
assert all(transform(i,w)==transform(j,w)for i,j in pairs)
assert all(sorted(p)==list(range(83))for p in w)
assert sum(map(len,o['exceptions'].values()))==10
original={f'{i},{j}':conflicts(i,j)for i,j in itertools.combinations(range(8),2)}
assert all(original.values())
# Fix parent charts and entry schedules. A source may take any destination
# belonging to some perfect matching of the remaining unary requirements.
N=83
def possible(dom,p):
    edges=[sum(1<<j for j,y in enumerate(p) if v>>y&1)for v in dom]
    assert all(v>>x&1 for x,v in enumerate(edges))
    for k in range(len(p)):
        for i in range(len(p)):
            if edges[i]>>k&1:edges[i]|=edges[k]
    return [sum(1<<p[j]for j in range(len(p))if dom[i]>>p[j]&1 and edges[j]>>i&1)for i in range(len(p))]
rng=random.Random(2222)
for _ in range(24):
    p=rng.sample(range(6),6);d=[rng.randrange(64)|(1<<y)for y in p]
    truth=[0]*6
    for v in itertools.permutations(range(6)):
        if all(x>>y&1 for x,y in zip(d,v)):
            for i,y in enumerate(v):truth[i]|=1<<y
    assert possible(d,p)==truth
def mask(i,t,fixed):
    t0=events[i+1][1];k=names[i+1]
    units=at(list(range(83)),t-t0-1)
    if t==t0+1 and fixed is None:return sum(1<<x for x in range(N)if H[x]==0)
    head=o['inputs'][k][t-1]
    return sum(1<<x for x,v in enumerate(units)if (v==head if fixed else H[v]==1))
def rows(i,fixed):
    k=names[i+1];t=events[i+1][1];pre=before(i,w)
    yield None,pre[D[k][t]],mask(i,t+1,None)
    for j in range(t+1,len(D[k])):
        yield (k,j),pre[D[k][j]],mask(i,j,fixed)
def assess(i,j,fixed):
    k=names[i+1];start=events[i+1][1];pre=before(i,w);p=transform(i,w)
    constraints=list(rows(i,fixed))
    if j is not None:constraints+=list(rows(j,fixed))
    out=[]
    for t in range(start+1,len(D[k])):
        d=[(1<<83)-1]*83
        for cell,x,u in constraints:
            if cell!=(k,t):d[x]&=u
        valid=possible(d,p);heads=mask(i,t,fixed)
        opts=[c for c,z in enumerate(pre)if valid[z]&heads]
        assert D[k][t] in opts
        out.append(opts)
    return out
out={}
for i,j in pairs[1:]:
    for x,y in ((i,j),(j,i)):
        out[names[x+1]]=[assess(x,l,fix)for fix in (False,True)for l in (None,y)]
for i in range(4):
    v=[len(x)for l in out.values()for x in l[i]]
    print(i,len(v),min(v),max(v),sum(v)/len(v),v.count(1))
assert all(set(b)<=set(a)and set(d)<=set(c)and len(b)>=29 for l in out.values()for a,b,c,d in zip(*l))
print('extra',sum(len(c)>1 and len(d)==1 for l in out.values()for a,b,c,d in zip(*l)))
files=[B,C,P,R,T,J,Z,J.with_suffix('.py'),R.with_suffix('.cpp')]
B.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in files},coordinates='zero-based raw through end, each list starts immediately after the final exception',old_conflicts=original,outputs=out)))
