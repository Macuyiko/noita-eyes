from ordinary_packing import *
def fast(T,n):
    keys=sorted(T,key=lambda c:-min(x.bit_count() for x in T[c]))
    compat={}
    for i,c in enumerate(keys):
        for j in range(i+1,len(keys)):
            d=keys[j]
            entries=[]
            for x in T[c]:
                bad=rot(x,1,n)|rot(x,n-1,n)
                bits=[mask(k for k in range(1,n) if not rot(y,k,n)&bad) for y in T[d]]
                entries.extend(sum(rot(b,k,n)<<(a*n) for a,b in enumerate(bits)) for k in range(n))
            compat[i,j]=entries
    best=[];nodes=0
    def step(chosen,free):
        nonlocal best,nodes
        nodes+=1
        if len(chosen)>len(best):best=chosen
        for q,(i,domain) in enumerate(free):
            if len(chosen)+len(free)-q<=len(best):return
            if not chosen:domain=mask(range(0,n*len(T[keys[i]]),n))
            while domain:
                low=domain&-domain;domain-=low
                k=low.bit_length()-1
                nxt=[(j,s) for j,d in free[q+1:] if (s:=d&compat[i,j][k])]
                if len(chosen)+1+len(nxt)>len(best):
                    step(chosen+[(keys[i],T[keys[i]][k//n],k%n)],nxt)
    step([],[(i,(1<<(len(T[c])*n))-1) for i,c in enumerate(keys)])
    return len(best),nodes,best


def check(T,n,answer):
    a,_,z=answer
    assert a==len(z)==len({c for c,x,k in z})==len({k for c,x,k in z})
    h=set()
    for c,x,k in z:
        assert x in T[c]
        h.update((i+k)%n for i in range(n) if x>>i&1)
    assert all((i+1)%n not in h for i in h)

def verify():
    rng=random.Random(2165)
    keys=[]
    for n in (5,7,9,13):
        for it in range(10):
            H=list(range(0,n-1,2))
            root=list(range(n));rng.shuffle(root)
            rows=[];cost=0
            for j in range(5):
                row=[];d=root.copy()
                for t in range(n*2):
                    h=rng.choice(H)
                    row.append(d[h])
                    if rng.random()<0.15:
                        i,k=rng.sample([i for i in range(n) if i!=h],2)
                        d[i],d[k]=d[k],d[i]
                        cost+=2
                    d=d[-1:]+d[:-1]
                rows.append(row)
            total,T=minima(rows,n)
            ans=fast(T,n)
            check(T,n,ans)
            assert total+n-ans[0]<=cost
            assert ans[0]==search(T,n)[0]
            keys.append(hashlib.sha256(json.dumps([root,H,rows]).encode()).hexdigest())
    return keys
if __name__=='__main__':
    p=Path(__file__)
    out=dict(sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (C,p,p.with_name('ordinary_clique.py'),p.with_name('ordinary_packing.py'))},coordinates='zero-based raw [start,end)',plants=verify())
    for s in (0,1):
        total,T=minima([x[s:] for x in json.loads(C.read_bytes())['full'].values()],83)
        group={c:v for c,v in T.items() if min(x.bit_count() for x in v)>=8}
        assert fast(group,83)[0]==search(group,83)[0]
        a,b,z=fast(T,83)
        check(T,83,(a,b,z))
        out[s]=dict(base=total,max_at_base=a,nodes=b,placement=z,lower=total+83-a)
        print(s,total,a,b,total+83-a,flush=True)
        p.with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
