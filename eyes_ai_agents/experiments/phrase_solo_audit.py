from phrase_solo import *
from phrase_open import plans,replay
from collections import Counter
def implied(m,r):
    g={}
    for i in range(23,87):
        if m[i]=='0':g.setdefault(r[i],[]).append(i)
    return [(x,y) for t in g.values()for x,y in itertools.combinations(t,2)]
def trial(rng,m,solo):
    a=[rng.randrange(1,37)*2 for _ in range(87)]
    if solo:
        for i in singles(m):a[i]=2
    for i,v in enumerate(m):
        if v=='1':a[i]=0
    root=rng.sample(range(83),83)
    while True:
        B=rng.sample(range(83),83)
        if B[0]not in a:break
    d={}
    for k,w in W.items():
        state=root[:];d[k]=[0]*24
        for h in w[23:]:
            d[k].append(state[a[h]])
            if a[h]:state=state[-1:]+state[:-1]
            else:state=[state[B.index(i)]for i in range(83)]
    r=labels([m,one(m)],d)
    assert r[0] and (not solo or r[1])
    ids=[i for i in range(23,87)if m[i]=='0']
    for i,j in implied(m,r[0]):assert a[i]==a[j]
    return (digest([root,B,a]),len(implied(m,r[0])),sum(a[i]==a[j]for i,j in itertools.combinations(ids,2)),int(bool(r[1])))
def plan(m):
    return tuple(next((i for i in [26,27] if m[W[k][i-1]]=='1'),0)for k in ('W1','E1','E2'))
if __name__=='__main__':
    f=Path(__file__);op=f.with_name('phrase_open.json')
    keys=json.loads(op.read_text())['keys']
    assert [tuple(p)for p,k,h in keys]==list(plans())
    for p,k,h in keys:replay(p,k);assert digest(k)==h
    a=data()
    rng=random.Random(2228)
    sample=rng.sample(a,64)
    controls=[[trial(rng,m,solo) for m in sample] for solo in (False,True)]
    print([(sum(v[1]for v in c),sum(v[2]for v in c),sum(v[3]for v in c))for c in controls],flush=True)
    freq=Counter();pairs=Counter();shape=Counter();surv=Counter()
    for m,r in zip(a,labels(a,D)):
        assert r
        p=implied(m,r);freq[len(p)]+=1;pairs.update(p)
        shape[plan(m)]+=1
    for m,r in zip(a,labels([one(m)for m in a],D)):
        assert len(singles(m))>=2
        if r:surv[plan(m)]+=1
    print(freq,shape,surv)
    assert set(surv)==set(shape)==set(plans())
    files=[f,C,op]+[f.with_name('phrase_'+x)for x in 'boundary.py boundary_run.py boundary_run.json fold.py letter.cpp letter.py open.py solo.py'.split()]
    f.with_suffix('.json').write_text(json.dumps(dict(hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files},coordinates='raw zero-based [24,end) except opening keys [24,35), template token IDs 0..86',pairs=pairs.most_common(),freq=freq,plans=shape.most_common(),single=surv.most_common(),controls=controls)))
