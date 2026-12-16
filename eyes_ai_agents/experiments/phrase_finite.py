from phrase_fold import *
import subprocess,collections
P=Path(__file__)
S=P.with_name('phrase_sparse.json')
M=json.loads(S.read_text())['guard_filter']
W=words()
def act(m,h):return 0 if h<24 else m>>(h-24)&1
def run(cases):
    s=[str(len(cases))]
    for m,rows,cap,*pin in cases:
        s.append(f'{m} {cap}')
        if pin:s.append(" ".join(map(str,pin[0])))
        for k,w in W.items():
            assert len(w)==len(rows[k])
            s.append(str(len(w))+' '+' '.join(f'{h} {c}'for h,c in zip(w,rows[k])))
    out=subprocess.check_output([P.parents[1]/'tmp/phrase_finite.exe'],input=('\n'.join(s)+'\n').encode()).splitlines()
    assert len(out)==len(cases)
    res=[]
    for (m,rows,*_),line in zip(cases,out):
        mask,v,n,d,*key=map(int,line.split())
        assert mask==m
        if v==1:
            perm=[key[:83],key[83:166]]
            for p in perm:
                spare=iter(sorted(set(range(83))-set(p)))
                p[:]=[next(spare) if i<0 else i for i in p]
                assert sorted(p)==list(range(83))
            heads={};action={};t=166
            for k,w in W.items():
                loc=list(range(83))
                for h,c in zip(w,rows[k]):
                    x=key[t];t+=1;b=act(m,h)
                    assert loc[c]==x==heads.setdefault(h,x) and b==action.setdefault(x,b)
                    loc=[perm[b][i]for i in loc]
            assert all(perm[b][x] not in action for x,b in action.items())
        res.append([m,v,n,d,key])
    print(collections.Counter(v for m,v,n,d,key in res),max(x[3]for x in res),flush=True)
    return res
rng=random.Random(2216)
cases=[];pinned=[]
for m in rng.sample(M,12):
    heads=[2*rng.randrange(18)+act(m,h) for h in range(87)]
    moves=[]
    for b in range(2):
        z=list(range(36,83));rng.shuffle(z)
        rest=list(range(36))+z[36:];rng.shuffle(rest)
        moves.append(z[:36]+rest)
    rows={}
    for k,w in W.items():
        state=list(range(83));rows[k]=[]
        for h in w:
            rows[k].append(state[heads[h]]);state=[state[i] for i in moves[act(m,h)]]
    cases.append((m,rows,1000))
    pinned.append((m,rows,-1000,[p.index(i) for p in moves for i in range(83)]))
known=run(pinned)
assert all(x[1]==1 for x in known)
controls=run(cases)
assert all(x[1]!=0 for x in controls)
target=run([(m,{k:D[k][1:]for k in W},1000) for m in M])
support={}
def pairs(lo,hi):
    return {(D['W1'][i],D['E1'][i])for i in range(lo,hi)if D['W1'][i]!=D['E1'][i]}
a,b=pairs(29,50),pairs(51,57)
assert (26,51) in a and (26,31) in b
assert len(set().union(*(a|b)))==15
for m in M:
    diff=[i for i,(h,g) in enumerate(zip(W['W1'],W['E1']),1) if i<57 and act(m,h)!=act(m,g)]
    assert diff[-1]==50 and all(i<29 for i in diff[:-1])
    assert len(diff) in (2,3)
    for i in [*range(29,50),*range(51,57)]:assert W['W1'][i-1]==W['E1'][i-1]
    support[m]=(16+len(diff)-1)//len(diff)
print(collections.Counter(support.values()))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:digest(p) for p in (C,S,P,P.with_suffix('.cpp'),P.with_name('phrase_fold.py'))},raw='zero based [1,end) common deck',controls=controls,target=target,pinned=known,support=support)))
