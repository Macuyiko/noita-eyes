from hold2_sched import *
src=Path(__file__)
def gaps(T):
    seen={};out={}
    for (k,i),x in T.items():
        if (k,x)in seen:out[k,i]=i-seen[k,x]
        seen[k,x]=i
    return out
def unroll(T,piv):
    # name each physical slot by its raw-2 occupant, removing the common rotation
    idx={};out={}
    for u,x in T.items():
        k,i=u
        if k not in idx:idx[k]=(list(range(83)),list(piv))
        loc,here=idx[k];j=(i-2)%len(piv)
        y=here[j];out[u]=loc[x]
        loc[x],loc[y]=loc[y],loc[x];here[j]=x
    return out
def conflict(pos,order,edges):
    opposite={}
    for n,(a,b)in enumerate(edges):
        x,y=pos[a],pos[b]
        if (a[1]-b[1])%order==0:
            if x!=y:return n
        elif x==y or opposite.setdefault(x,y)!=y or opposite.setdefault(y,x)!=x:return n
    return -1
def plant(s):
    rng=random.Random(226000+s)
    X=rng.randrange(82)
    outer=rng.sample(range(83),83);inner=rng.sample(range(82),82)
    heads=rng.sample(range(82),37);first=heads[0]
    rows={};tapes={};labels={};initial={}
    for k,row in D.items():
        a=inner[:];b=outer[:];ct=[None]
        for i in range(1,len(row)):
            p=first if i==1 else rng.choice(heads)
            tapes[k,i]=p
            x=a[p];ct.append(b[x])
            if i>=2:labels[k,i]=initial[x]
            b[x],b[82]=b[82],b[x];a[p],a[X]=a[X],a[p];a=a[s:]+a[:s]
            if i==1:
                initial=b[:82];start=[initial[x] for x in a]
        rows[k]=ct
    t=trace(rows);assert t==labels
    L=82//math.gcd(82,s)
    for u,l in gaps(t).items():
        if l<=L:assert tapes[u]==(X-s*l)%82
    if L<=2:
        piv=[start[(X+j*s)%82]for j in range(L)]
        pos=unroll(t,piv)
        seen={};edges=[]
        for u,v in pos.items():
            assert v==start[(tapes[u]+(u[1]-2)*s)%82]
            edges.append((u,seen.setdefault(tapes[u],u)))
        assert conflict(pos,L,edges)==-1
    return hashlib.sha256(bytes(outer+inner+heads+[X,s])).hexdigest()
if __name__=='__main__':
    tests=[plant(s)for s in range(82)]
    assert len(set(T.values()))==82
    lags=gaps(T);x=('W1',44);y=('W1',74)
    assert (x,y) in ties and (lags[x],lags[y])==(12,27)
    assert all((lags[x]-lags[y])*s%82 for s in range(82)if s not in (0,41))
    print([(a,b,lags[a],lags[b]) for a,b in ties if a in lags and b in lags and max(lags[a],lags[b])<=41 and lags[a]!=lags[b]])
    hist={}
    for n in (1,2):
        counts=Counter(conflict(unroll(T,p),n,ties)for p in itertools.permutations(sorted(set(T.values())),n))
        print(n,counts,[(ties[i] if i!=-1 else None) for i in counts])
        hist[n]=dict(counts)
    print(Counter(82//math.gcd(82,s) for s in range(82)))
    print({n:len(set(d for d in lags.values()if d<=n))for n in (41,82)})
    files=[src,C,file]+[src.with_name(x+'.py')for x in ('branch_min','branch_phase','hold_class')]
    src.with_suffix('.json').write_text(json.dumps(dict(scope='raw zero-based header-inclusive [1,end), common reset, exposed',tests=tests,hist=hist,ties=ties,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files}),indent=2))
