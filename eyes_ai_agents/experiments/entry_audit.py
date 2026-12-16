from entry_key import *
V=Path(__file__)
def screen(dat,details=False):
    best,small,n=lower(dat)
    cs=list(cases(dat))
    opt=[];keys=[];models=[]
    for case in cs:
        opts=tables(case)
        assert not run(case,opts,13)
        if not run(case,opts,14):continue
        opt.append(sorted(case[0]))
        if details:
            k=physical(case,False)
            if k:models.append(k)
            k=physical(case,True)
            if k:
                z=replay(k);assert len(z['ties'])==47
                z['wheels']=k;z['hash']=sha(json.dumps(z,sort_keys=True).encode())
                keys.append(z)
    return dict(bound=best,small=small,consistent=n,full_cycle=len(cs),masks=opt,keys=keys,models=models)
def validate():
    rng=random.Random(2172);checks=[]
    for i in range(24):
        A=rng.sample(range(83),83);B=A[:]
        moved=rng.sample(range(83),i)
        for t,h in enumerate(moved):B[h]=A[moved[t-1]]
        X={t:rng.randrange(83) for t in cols}
        dat={t:tuple((A,B)[j%2][(X[t]+v)%83] for j,v in enumerate(off)) for t in cols}
        rows=layout(dat)
        same={c for c in set(rows[0])&set(rows[1]) if A.index(c)==B.index(c)}
        case=same,(set(rows[0])&set(rows[1]))-same,parts(rows,same)
        assert case[-1] and all(g==0 for p,g,z in case[-1])
        cap=sum(x!=y for x,y in zip(A,B))
        assert run(case,tables(case),cap)
        checks.append(sha(json.dumps([A,B,X]).encode()))
    return checks
if __name__=='__main__':
    target=screen(data,True)
    assert target['keys']
    print(len(target['keys']),len(target['models']),flush=True)
    rng=random.Random(2172)
    ctrl=[]
    for _ in range(3):
        m=rng.sample(range(83),83)
        dat={i:tuple(m[x] for x in r) for i,r in data.items()}
        s=screen(dat)
        assert sorted(s['masks'])==sorted(sorted(m[c] for c in f) for f in target['masks'])
        ctrl.append(sha(bytes(m)))
    calls=[]
    for i in [*range(27,32),*range(57,62)]:
        row=[D[k][j] for k,j in [('W1',i),('E2',i+5),('W1',i+30),('E2',i+40)]]
        for a,b in itertools.permutations(range(4),2):
            if any(r[a]==row[a] for r in data.values()):continue
            outputs={z[b%2][(z[a%2].index(row[a])+off[b]-off[a])%83] for z in target['models']}
            if len(outputs)==1:calls.append((i,a,b,row[a],outputs.pop(),row[b]))
    print(calls,flush=True)
    out=dict(sha256={p.name:sha(p.read_bytes()) for p in (C,P,Q,R,Z,V,V.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive. W1 i, E2 i+5, W1 i+30, E2 i+40. [32,57)',seed=2172,target=target,model_hashes=[sha(json.dumps(z).encode()) for z in target['models']],plants=validate(),renames=ctrl,calls=calls)
    V.with_suffix('.json').write_text(json.dumps(out,indent=1)+'\n')
