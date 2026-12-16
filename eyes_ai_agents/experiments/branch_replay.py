from branch_physical import *
def direct(e,d,s,l,r):
    # table before raw i gives root index at each slot
    pre={};post={};reads=defaultdict(list);adj=defaultdict(list)
    for k in rs:
        a=list(range(83))
        for t,c in enumerate(d[k],25):
            u=k,t
            pre[u]=a
            if u in e:a=a[l:l+r]+a[:l]+a[l+r:]
            a=a[-s:]+a[:-s]
            post[u]=a
            reads[c].append(u)
    for a,b in trim():
        if a not in pre:continue
        x,y=[d[k][t-25]for k,t in (a,b)]
        adj[x].append((y,a,b));adj[y].append((x,b,a))
    root=max(adj,key=lambda x:len(adj[x]))
    def test(z):
        pos={root:z};q=[root];flags={};forbidden=set()
        for x in q:
            for u in reads[x]:
                h=pre[u].index(pos[x])
                if flags.setdefault(h,u in e)!=(u in e):return False
                forbidden.add(post[u].index(pos[x]))
            if forbidden.intersection(flags):return False
            for y,a,b in adj[x]:
                v=pre[b][pre[a].index(pos[x])]
                if y in pos:
                    if v!=pos[y]:return False
                elif v in pos.values():return False
                else:pos[y]=v;q.append(y)
        return True
    return any(test(z)for z in range(83))
rng=random.Random(22261)
audit=[]
for i in ix.values():
    e=cases[i];d,tr,k,digest=plant(rng,e)
    assert direct(e,d,*map(int,k.split(',')))
    _,a,b=map(int,rng.choice(p[str(i)]).split(','))
    s=rng.randrange(1,83)
    l,r=83-max(s*a%83,s*b%83),min(s*a%83,s*b%83)
    audit.append((i,digest,s,l,r,direct(e,rs,s,l,r)))
print(len(audit),sum(x[-1]for x in audit))
f=Path(__file__)
f.with_suffix('.json').write_text(json.dumps(dict(samples=audit,sha256=hashlib.sha256(f.read_bytes()).hexdigest())))
