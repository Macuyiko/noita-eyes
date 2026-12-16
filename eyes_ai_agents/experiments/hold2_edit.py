from hold2_walk import *
src=Path(__file__)
windows=[('E1','W1',25,50),('E4','E5',21,43)]
def paths(a,b,l,r,tok,mode='free',order=82):
    # delta = second minus first in units of b-a
    layers=[{0:(0,[])}]
    for i in range(l,r):
        q={}
        for d,(cost,_) in layers[-1].items():
            for e in (0,1):
                if not e and (d==0)!=(tok[a,i]==tok[b,i]):continue
                if e and mode=='literal' and D[a][i]==D[b][i]:continue
                for step in ([-1,0,1] if e and mode!='sync' else [0]):
                    v=(d+step)%order
                    if v not in q or cost+e<q[v][0]:q[v]=(cost+e,[])
                    if cost+e==q[v][0]:q[v][1].append((d,e,step))
        layers.append(q)
    return layers
def best(layers):
    return min((v[0]for v in layers[-1].values()),default=None)
def silent(dp,a,b,l,r):
    # Break ties among minimum-edit paths by fewest edits on equal outputs.
    costs={0:0}
    for i in range(l,r):
        q={}
        for d,(cost,choices) in dp[i-l+1].items():
            def key(item):
                u,e,s=item
                return costs[u]+e*int(D[a][i]==D[b][i])
            q[d]=min(map(key,choices))
            choices[:]=[c for c in choices if key(c)==q[d]]
        costs=q
    return min(costs[d] for d in costs if dp[-1][d][0]==best(dp))
def sample(rng,a,b,l,r,mode,dp):
    d=0;edits=[];bits={}
    for i in reversed(range(l,r)):
        d,e,s=rng.choice(dp[i-l+1][d][1])
        if e:edits.append(i)
        bits[a,i],bits[b,i]=(1,0) if s==-1 else (0,1) if s==1 else (0,0)
    return sorted(edits),bits
def place(rng,mode,rot,dps):
    bits={(k,2):1 for a,b,l,r in windows for k in (a,b)};ed={};reads=defaultdict(list);edges=defaultdict(list)
    for (a,b,l,r),dp in zip(windows,dps):
        ed[a],z=sample(rng,a,b,l,r,mode,dp)
        bits.update(z)
        phases={}
        for k in [a,b]:
            p=0
            for i in range(1,r):
                phases[k,i]=p
                c=bits.get((k,i),0)
                if i>=2:reads[T[k,i]].append((p,c))
                p=(p+rot[c])%82
        for i in range(l,r):
            if i in ed[a]:continue
            u,v=T[a,i],T[b,i];delta=phases[b,i]-phases[a,i]
            edges[u].append((v,delta));edges[v].append((u,-delta))
    seen=set();comps=[]
    for x in reads:
        if x in seen:continue
        L=[x];q={x:0}
        for u in L:
            for v,d in edges[u]:
                j=(q[u]+d)%82
                if v not in q:q[v]=j;L.append(v)
                if q[v]!=j:return
        if len(set(q.values()))!=len(q):return
        seen.update(q);comps.append(q)
    rng.shuffle(comps);comps.sort(key=lambda q:(len(q),sum(len(reads[x]) for x in q)),reverse=True)
    X={};used={0};H={0:0}
    for q in comps:
        req={}
        for v in q:
            for p,c in reads[v]:
                if req.setdefault((q[v]-p)%82,c)!=c:return
        choices=[]
        for i in range(82):
            if any((v+i)%82 in used for v in q.values()):continue
            h={(v+i)%82:c for v,c in req.items()}
            if any(H.get(x,c)!=c for x,c in h.items()):continue
            choices.append((len(h.keys()-H.keys()),rng.random(),i,h))
        if not choices:return
        _,_,i,h=min(choices)
        H.update(h);used.update((v+i)%82 for v in q.values())
        X.update({x:(v+i)%82 for x,v in q.items()})
    if len(H)>37:return
    deck=[None]*83;deck[0]=D['E1'][1]
    for x,i in X.items():deck[i]=x
    free=iter(sorted(set(range(83))-set(deck)))
    for i in range(83):
        if deck[i] is None:deck[i]=next(free)
    tapes={}
    for a,b,l,r in windows:
        for k in (a,b):
            p=0;tapes[k]=[]
            for i in range(1,r):
                y=0 if i==1 else (X[T[k,i]]-p)%82
                if H[y]!=bits.get((k,i),0):return
                tapes[k].append(y);p=(p+rot[H[y]])%82
        if ed[a]!=[i for i,(u,v)in enumerate(zip(tapes[a],tapes[b]),1) if u!=v]:return
    return dict(deck=deck,shifts={h:rot[c] for h,c in H.items()},rot=rot,edits=ed,tapes=tapes)
def replay(w,mode):
    assert sorted(w['deck'])==list(range(83))
    f={int(k):v for k,v in w['shifts'].items()}
    assert len(f)<=37 and set(f.values())==set(w['rot'])
    for a,b,l,r in windows:
        for k in (a,b):
            d=w['deck'][:];p=0;ct=[]
            for h in w['tapes'][k]:
                i=(h+p)%82;ct.append(d[i]);d[i],d[-1]=d[-1],d[i];p=(p+f[h])%82
            assert ct==D[k][1:r]
        edits=[i for i,(x,y)in enumerate(zip(w['tapes'][a],w['tapes'][b]),1) if x!=y]
        assert edits==w['edits'][a] and len(edits)==best(paths(a,b,l,r,T,mode))
        if mode=='sync':assert all(f[x]==f[y] for x,y in zip(w['tapes'][a],w['tapes'][b]))
def fit(mode):
    rng=random.Random(22551)
    dps=[paths(*w,T,'literal' if mode=='free' and w[0]=='E1' else mode) for w in windows]
    for dp,w in zip(dps,windows):silent(dp,*w)
    for i in range(2000):
        rot=(17,19) if i<100 else rng.choice(pairs)
        w=place(rng,mode,rot,dps)
        if w and len(set(w['shifts'].values()))==2:
            replay(w,mode)
            print(mode,i,w['rot'],len(w['shifts']),w['edits'],flush=True)
            return w
def digest(b):return hashlib.sha256(b).hexdigest()
def control(seed,rot):
    rng=random.Random(seed)
    deck=rng.sample(range(83),83)
    heads=rng.sample(range(82),37)
    shifts={h:rot[i%2] for i,h in enumerate(heads)}
    n=82//math.gcd(82,rot[1]-rot[0])
    rows={};tapes={};positions={}
    for a,b,l,r in windows:
        for k in (a,b):
            tape=rng.choices(heads,k=r-1)
            if k==b:
                tape[:l-1]=tapes[a][:l-1]
                for i in range(l-1,r-1):
                    if rng.random()<0.75:tape[i]=tapes[a][i]
            tapes[k]=tape
            d=deck[:];out=[None];p=0
            for i,h in enumerate(tape,1):
                j=(h+p)%82;positions[k,i]=j
                out.append(d[j]);d[j],d[82]=d[82],d[j];p=(p+shifts[h])%82
            rows[k]=out
        tok=trace(rows)
        assert all((tok[a,i]==tok[b,i])==(positions[a,i]==positions[b,i]) for i in range(l,r))
        assert best(paths(a,b,l,r,tok,'free',n))<=sum(x!=y for x,y in zip(tapes[a],tapes[b]))
    return digest(bytes(deck+heads+list(shifts.values())+sum(tapes.values(),[])))
if __name__=='__main__':
    tests=[control(225500+i,p) for i,p in enumerate(pairs+[(1,42),(0,41)])]
    results={}
    for m in ['free','sync','literal']:
        results[m]=[]
        for w in windows:
            row=[]
            for n in (2,41,82):
                dp=paths(*w,T,m,n)
                row.append([n,best(dp),silent(dp,*w) if dp[-1] else None])
            results[m].append(row)
    print(results)
    witnesses={m:fit(m) for m in ['free','sync']}
    files=[src,C,file,src.with_name('hold2_pack.json')]+[src.with_name(v+'.py')for v in ['branch_min','branch_phase','hold2_walk','hold_class']]
    out=dict(scope='raw zero-based header-inclusive [1,end), common reset, no extra ties, exposed',windows=windows,bounds=results,witnesses=witnesses,controls=tests,hashes={v.name:digest(v.read_bytes())for v in files})
    for mode,w in witnesses.items():
        w['key_sha256']=digest(bytes(w['deck']+[w['shifts'].get(i,255)for i in range(82)]))
    src.with_suffix('.json').write_text(json.dumps(out,indent=2))
    for mode,w in json.loads(src.with_suffix('.json').read_bytes())['witnesses'].items():
        replay(w,mode)
        for (a,b,l,r),row in zip(windows,results[mode]):
            assert all((k,s)==(len(w['edits'][a]),sum(D[a][i]==D[b][i] for i in w['edits'][a])) for n,k,s in row)
