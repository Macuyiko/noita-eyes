from hold2_pivot import *
src=Path(__file__)
def residues(tok,edges):
    adj=defaultdict(list)
    for a,b in edges:
        for i,j in [(a,b),(b,a)]:
            adj[tok[i]].append((tok[j],j[1]-i[1]))
    parts=[];seen=set()
    for x in sorted(set(tok.values())):
        if x in seen:continue
        L=[x];X={x:0}
        for v in L:
            for y,c in adj[v]:
                if y not in X:L.append(y);X[y]=(X[v]+c)%41
                assert X[y]==(X[v]+c)%41
        seen.update(X)
        H={}
        for (k,i),t in tok.items():
            if t in X:H.setdefault((X[t]-i)%41,(k,i))
        parts.append([X,H])
    return max(parts,key=lambda p:len(p[1]))
def control2(s):
    rng=random.Random(226100+s);deck=rng.sample(range(83),83)
    heads=rng.sample(range(82),37);first=heads[0]
    rows={};tapes={};labels={}
    for k,row in D.items():
        d=deck[:];y=list(range(82));ct=[None]
        for i in range(1,len(row)):
            p=first if i==1 else rng.choice(heads)
            tapes[k,i]=p
            x=y[p];ct.append(d[p])
            if i>=2:labels[k,i]=initial[x]
            d[p],d[82]=d[82],d[p]
            q=(p+41)%82
            for v in (d,y):
                v[p],v[q]=v[q],v[p]
                v[:82]=v[s:82]+v[:s]
            if i==1:initial=dict(zip(y,d[:82]));start={initial[x]:j for j,x in enumerate(y)}
        rows[k]=ct
    t=trace(rows);assert t==labels
    groups={};edges=[]
    for u,x in t.items():
        assert (start[x]-(u[1]-2)*s-tapes[u])%41==0
        edges.append((u,groups.setdefault(tapes[u],u)))
    if s%41:assert len(residues(t,edges)[1])<=37
    else:assert len(set(t.values()))<=74
    return hashlib.sha256(bytes(deck+heads+[s])).hexdigest()
if __name__=='__main__':
    tests=[control2(s)for s in range(82)]
    X,H=residues(T,ties)
    print(len(X),len(H))
    assert len(X)==20 and len(H)==41
    assert len(set(T.values()))==82
    for n in (1,2):
        for p in itertools.permutations(sorted(set(T.values())),n):
            v=sorted(set(T.values()));where=[v.index(x)for x in p];at={}
            for i in range(2,85):
                j=v.index(T['E2',i]);h=where[(i-2)%n]
                at[i]=j;v[j],v[h]=v[h],v[j]
            if n==1:assert at[39]!=at[74]
            else:
                partners={};bad=False
                for a,b in [ties[0],ties[4]]:
                    assert a[0]==b[0]=='E2' and (b[1]-a[1])%2
                    x,y=at[a[1]],at[b[1]]
                    if x==y or partners.setdefault(x,y)!=y or partners.setdefault(y,x)!=x:bad=True
                assert bad
    paths=[C,file,src,src.with_name('hold2_pivot.py'),src.with_name('hold2_pivot.json')]+[src.with_name(x+'.py')for x in ('branch_min','branch_phase','hold_class')]
    src.with_suffix('.json').write_text(json.dumps(dict(scope='raw zero-based header-inclusive [1,end), common reset, exposed',component=X,inputs=H,controls=tests,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in paths}),indent=2))
