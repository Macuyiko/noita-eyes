from branch_min import *
f=Path(__file__)
def play(key,d):
    head=key['readable'];A=key['ordinary'];u=list(range(83));assert sorted(key['deck'])==u
    for p in [A,*key['actions'].values()]:
        assert sorted(p)==u and set(p[i] for i in head).isdisjoint(head)
        assert all(p.index(h)==A.index(h)for h in head)
    inputs={};moves={}
    for k,r in d.items():
        state=key['deck'][:];last=-1;inputs[k]=[];moves[k]=[]
        for t,c in enumerate(r[1:],1):
            h=state.index(c)
            assert h in head,(k,t,h)
            inputs[k].append(h)
            p=key['actions'].get(f'{last},{h}',A)
            if p!=A:moves[k].append(t)
            state=[state[p.index(i)]for i in u]
            last=h
    return inputs,moves
import random
def enc(key,x):
    out={};acts={}
    for k,row in x.items():
        state=[key['deck'].index(c)for c in range(83)]
        last=-1;out[k]=[None];acts[k]=[None]
        for j in row:
            out[k].append(state.index(j))
            p=key['actions'].get(f'{last},{j}',key['ordinary'])
            state=[p[i]for i in state]
            acts[k].append(p);last=j
    return out,acts
def deadlines(d,acts):
    results=[]
    for a,b in itertools.combinations(d,2):
        end=min(len(d[a]),len(d[b]))
        t=next((i for i in range(1,end)if d[a][i]!=d[b][i]),end)
        for k,l in [(a,b),(b,a)]:
            for j in range(t,end-1):
                c=d[k][j]
                if c!=d[l][j+1]:continue
                lo=t+int(c in (d[a][t+1],d[b][t+1]))
                assert any(acts[a][i]!=acts[b][i]for i in range(lo,j-1))
                results.append([k,l,t,lo,j,c])
    return results
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def audit(key,d):
    x,m=play(key,d)
    assert len(set(itertools.chain(*x.values())))==37
    ct,acts=enc(key,x)
    assert all(ct[k][1:]==r[1:]for k,r in d.items())
    z=deadlines(d,acts)
    assert ['W2','E3',6,7,11,60] in z and ['E2','W1',25,25,27,52] in z
    A=key['ordinary']
    h=key['readable']
    # Under a common incoming map R, a second step reads from p^-1(R(h)).
    diff=[j for j in h if acts['E2'][25].index(A.index(j))!=acts['W1'][25].index(A.index(j))]
    assert diff
    print(m,len(z),[v for v in z if v[2]!=v[3]],len(diff))
    return dict(digest=sha(key),moves=m,deadlines=z,two_step_differences=diff,inputs=x)
def controls():
    rng=random.Random(2230);res=[]
    for _ in range(32):
        h=rng.sample(range(83),37)
        feed=rng.sample(sorted(set(range(83))-set(h)),37)
        def move():
            p=[-1]*83
            for i,j in zip(feed,h):p[i]=j
            v=sorted(set(range(83))-set(h));rng.shuffle(v)
            for i in range(83):
                if p[i]<0:p[i]=v.pop()
            return p
        key=dict(deck=rng.sample(range(83),83),readable=h,ordinary=move(),actions={f'{a},{b}':move()for a in h for b in h if rng.random()<0.1})
        x={}
        for k,r in D.items():
            shared=max([(next((i for i in range(1,min(len(r),len(D[l])))if D[l][i]!=r[i]),1)-1,l)for l in x],default=(0,''))
            n,l=shared;x[k]=x.get(l,[])[:n]+rng.choices(h,k=len(r)-1-n)
        out,act=enc(key,x)
        assert play(key,out)[0]==x
        z=deadlines(out,act)
        res.append((sha(key),len(z),sum(t!=j for _,_,t,j,*_ in z)))
    print('controls',len(res),sum(y for x,y,z in res),sum(z for x,y,z in res))
    return res
if __name__=='__main__':
    runs=[audit(json.loads(f.with_name('delay_'+name+'.json').read_text()),D)for name in ('reduce','solve')]
    files=[f,C,P]+[f.with_name('delay_'+s)for s in ('reduce.json solve.json reduce.txt reduce.cpp fit.py solve.py new.cpp').split()]
    f.with_suffix('.json').write_text(json.dumps(dict(runs=runs,controls=controls(),coordinates='raw zero-based [1,end), deadline intervals [lo,j-1)',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files})))
