from phrase_gap import *
H=Path(__file__)
def cells(k,a,b):return {(k,i) for i in range(a,b)}
def same(k,i,l,j,n=1):
    for t in range(n):
        assert w[k][i+t-1]==w[l][j+t-1]
        yield (k,i+t),(l,j+t)
ties=[*same('W1',30,'E1',30,4),*same('W1',30,'E2',35,4),
      *same('W1',34,'W1',64,5),*same('W1',59,'W1',89),
      *same('E1',42,'E2',47),*same('E1',45,'E2',50)]
assert D['W1'][28]==D['E2'][27]==52 and D['W1'][33]!=D['E1'][33]
for k,i,l,j in [('E2',29,'E1',42),('E2',33,'E2',47),('W1',30,'W1',38),('W1',59,'W1',68),('W1',89,'W1',99),('E1',45,'E1',98),('E2',50,'E2',102)]:
    assert D[k][i]==D[l][j]
gap=cells('W1',60,64)
early=[cells('W1',25,28)|cells('E2',25,28),cells('W1',25,33)|cells('E1',25,33),cells('E2',25,47)|cells('E1',25,42)]
late=[cells('W1',30,34)|gap,cells('W1',60,69)|cells('W1',90,99),cells('E1',45,98)|cells('E2',50,103)]
# Exact minimum cost cover of the six necessary clauses, using only the listed ties.
def cover(shared,ngap):
    req=(early if shared else [])+late
    classes={u:{u} for u in ct}
    for x,y in ties:
        t=classes[x]|classes[y]
        for u in t:classes[u]=t
    dp={(0,0):[]}
    for u,g in classes.items():
        if u!=min(g):continue
        bits=sum(1<<i for i,c in enumerate(req)if g&c)
        for (old,n),picked in list(dp.items()):
            ix=(old|bits,n+len(g&gap))
            cand=picked+sorted(g)
            if ix not in dp or len(cand)<len(dp[ix]):dp[ix]=cand
    return dp[(2**len(req)-1,ngap)]
def controls():
    rng=random.Random(2220)
    # Distinct fixed action for every exceptional head, ordinary heads share one.
    for i in range(24):
        ordinary=set(rng.sample(range(171),rng.randrange(110,170)))
        key={h:rng.randrange(18)+(0 if h in ordinary else 18)for h in range(171)}
        moves={}
        for h in [-1]+list(range(18,36)):
            z=rng.sample(range(36,83),47);rest=list(range(36))+z[36:];rng.shuffle(rest)
            moves[h]=z[:36]+rest
        start=rng.sample(range(83),83);r={}
        for k,line in w.items():
            state=start[:];r[k]=[]
            for h in line:
                r[k].append(state[key[h]])
                state=[state[t]for t in moves[-1 if h in ordinary else key[h]]]
        s=Screen(w,r);assert s(ordinary);s.close()
def check():
    controls()
    bounds={str(shared):[cover(shared,n)for n in range(5)]for shared in (False,True)}
    print({k:list(map(len,v))for k,v in bounds.items()})
    F=Z.with_name('phrase_four.json')
    old=json.loads(F.read_text())['survive']
    s=Screen(w,rows)
    for m in old:assert s(set(range(171))-set(m))
    s.close()
    # Discard the common prefix entirely and allow arbitrary exceptions.
    v={k:r[24:] for k,r in w.items()};r={k:t[24:] for k,t in rows.items()}
    s=Screen(v,r);records=[]
    for guard in (True,False):
        for forbid in (set(),set(w['W1'][59:63])):
            cs=[]
            for b in range(7):
                m=fit(v,s,guard,forbid,b,2220,cs)
                if m is not None:break
            assert m is not None
            for c in cs:assert not s(c,guard)
            print(guard,forbid,b,m)
            records.append(dict(guard=guard,forbid=sorted(forbid),budget=b,open=m,clauses=cs))
    s.close()
    H.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (C,Q,P,F,H,Z,Z.with_suffix('.cpp'))},raw='zero based [25,end) W1 E2 E1; N2219 crosscheck [1,end)',ties=ties,bounds=bounds,records=records,previous=len(old))))
if __name__=='__main__':check()
