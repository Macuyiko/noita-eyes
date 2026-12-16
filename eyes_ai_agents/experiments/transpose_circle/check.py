import hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
deps=[R/'data/corpus.json',P.parent/'omission_actual/inputs.json',P/'run.py',P/'PLAN.md',P/'source/receipt.json']
for field,p in zip(['corpus_sha256','control_sha256','code_sha256','plan_sha256'],deps):assert r[field]==sha(p)
for row in json.loads(deps[4].read_text())['files']:
    p=P/'source'/row['file'];assert row['http']==200 and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'];deps.append(p)
def weights(rows,n):
    # Only differences ending at the newly emitted symbol can increase.
    w=[[0 if a==b else 1 for b in range(n)] for a in range(n)]
    for row in rows:
        counts=[0]*n
        for b in row:
            counts[b]+=1
            for a in range(n):
                if a!=b:w[a][b]=max(w[a][b],1+counts[b]-counts[a])
    return w
def inspect(rows,fit,n):
    w=weights(rows,n);assert w==fit['weights']
    assert [x['lam'] for x in fit['certificates']]==list(range(n+1))
    for row in fit['certificates']:
        lam=row['lam'];assignment=row['assignment'];u=row['u'];v=row['v']
        assert sorted(assignment)==list(range(n)) and len(u)==len(v)==n
        assert all(isinstance(x,int) for x in u+v)
        cost=0
        for a in range(n):
            for b in range(n):
                entry=lam if a==b else w[a][b]
                assert u[a]+v[b]<=entry
                if b==assignment[a]:assert u[a]+v[b]==entry;cost+=entry
        assert row['cost']==cost==sum(u)+sum(v)
    bound=max((x['cost']-n+x['lam']-1)//x['lam'] for x in fit['certificates'] if x['lam'])
    assert bound==fit['support_lower_bound'] and fit['excluded_caps']==[cap for cap in [26,37,41] if bound>cap]
    return bound
def physical(word,initial,S):
    n=len(initial);positions={card:i for i,card in enumerate(initial)};original=positions.copy();counts=[0]*n;holes=[x for x in initial if x not in S];out=[]
    for p in word:
        a=positions[p];b=(a+1)%n;c=next(card for card,pos in positions.items() if pos==b)
        positions[p]=b;positions[c]=a;counts[c]+=1;out.append(c)
        assert all(positions[x]==(original[x]-counts[x])%n for x in holes)
        for i,x in enumerate(holes):
            y=holes[(i+1)%len(holes)];d=(original[y]-original[x])%n or n
            now=(positions[y]-positions[x])%n or n
            assert now==d+counts[x]-counts[y] and now>=1
    return out
tiny=0
for n in [3,4]:
    for tail in itertools.permutations(range(1,n)):
        initial=[0,*tail]
        for size in [1,2]:
            for S in itertools.combinations(range(n),size):
                for word in itertools.product(S,repeat=4):
                    row=physical(word,initial,S);w=weights([row],n)
                    for lam in range(n+1):
                        brute=min(sum(lam if i==perm[i] else w[i][perm[i]] for i in range(n)) for perm in itertools.permutations(range(n)))
                        assert brute<=n+lam*size
                    tiny+=1
assert tiny==r['tiny_cases']==702
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036
keyhashes=[];inputhashes=[]
for plant in r['plants']:
    h=plant['h'];initial=plant['initial'];S=plant['S'];assert sorted(initial)==list(range(83)) and len(S)==len(set(S))==26
    assert list(plant['raw'])==list(c)
    for name,a in c.items():
        assert len(plant['raw'][name])==len(a) and len(plant['inputs'][name])==len(a)-h
        assert set(plant['inputs'][name])<=set(S)
        assert physical(plant['inputs'][name],initial,S)==plant['raw'][name][h:]
    rows=[a[h:2*len(a)//3] for a in plant['raw'].values()]
    bound=inspect(rows,plant['fit'],83);assert bound<=26
    holes=[x for x in initial if x not in S];gaps=[(initial.index(holes[(i+1)%len(holes)])-initial.index(a))%83 for i,a in enumerate(holes)]
    assert gaps==plant['gaps'] and sum(gaps)==83
    w=weights(rows,83);assert all(gaps[i]>=w[a][holes[(i+1)%len(holes)]] for i,a in enumerate(holes))
    keyhashes.append(hashlib.sha256(json.dumps(dict(initial=initial,S=S,shift=1),sort_keys=True,separators=(',',':')).encode()).hexdigest())
    inputhashes.append(hashlib.sha256(json.dumps(plant['inputs'],sort_keys=True,separators=(',',':')).encode()).hexdigest())
control=json.loads(deps[1].read_text())['control']['rows'];summary=[]
for h,actual in enumerate(r['actual']):
    assert actual['h']==h
    rows=[a[h:2*len(a)//3] for a in c.values()]
    assert actual['train_cells']==sum(map(len,rows))==(688 if h==0 else 679)
    assert actual['prefix_alphabet']==len(set(itertools.chain.from_iterable(rows)))>41
    bound=inspect(rows,actual['fit'],83)
    other=[a[h:2*len(a)//3] for a in control];assert r['controls'][h]['h']==h
    cbound=inspect(other,r['controls'][h]['fit'],83)
    best=next(x for x in actual['fit']['certificates'] if x['lam'] and (x['cost']-83+x['lam']-1)//x['lam']==bound)
    summary.append(dict(h=h,bound=bound,control_bound=cbound,first_winning_lambda=best['lam'],cost=best['cost']))
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},summary=summary,plant_key_sha256=keyhashes,plant_input_sha256=inputhashes,certificates_checked=504,tiny_cases=tiny)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
