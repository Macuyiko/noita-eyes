from fresh_load import *
A=Path(__file__)
rng=random.Random(2133)
data=json.loads(C.read_bytes())['full']
edges=policies(data)[1]
assert len(edges)==60
def planted(h,q):
    phase=(0,*q)
    pts={k:[rng.randrange(37) for x in r] for k,r in data.items()}
    for group in components(edges):
        y=rng.randrange(37)
        for k,t in group:pts[k][t]=y
    root=rng.sample(range(83),83);H=rng.sample(range(83),37)
    rows={}
    for k,row in data.items():
        seen=[]; chart=list(range(83)); r=row[:h]
        for t in range(h,len(row)):
            x=root[(t+phase[t%5]+H[pts[k][t]])%83]
            y=chart[x];r.append(y)
            if y not in seen:seen.append(y)
            if len(seen)>1:
                a,b=rng.sample(seen,2)
                chart[a],chart[b]=chart[b],chart[a]
        rows[k]=r
    g=profile(groups(rows,h,edges),q)
    shifts=[root.index(next(iter(p))) for p,s in g]
    shifts=[(x-shifts[0])%83 for x in shifts]
    z=bytearray(rules(g,rows,h,edges,q))
    for j in range(1,len(g)):
        for t in range(83):
            if t!=shifts[j]:z.extend((0,j,t))
    out=(ct.c_uint64*84)()
    assert native(pack(g,83),37,len(g),10000,out,bytes(z),len(z)//3,*cuts(rows,h,q))==1
    assert list(out)[1:1+len(g)]==shifts
    return hashlib.sha256(bytes(root+H+list(q))).hexdigest()
def compare(h,q,cap):
    # Directly enumerate only the three largest components. Compute disallowed
    # read positions from membership in actual panel prefixes, no ban table.
    g=profile(groups(data,h,edges),q)[:3]
    b=rules(profile(groups(data,h,edges),q),data,h,edges,q)
    z=bytes(x for j in range(0,len(b),3) if max(b[j:j+2])<3 for x in b[j:j+3])
    out=(ct.c_uint64*84)()
    D=admissible(data,h)
    phase=(0,*q)
    def clock(u):return u[1]+phase[u[1]%5]
    first=[(u,next(iter(d))) for u,d in D.items() if len(d)==1]
    def brute():
        for j,k in itertools.product(range(83),repeat=2):
            pos={x:(f[0]+a)%83 for (p,s),a in zip(g,[0,j,k]) for x,f in p.items()}
            if len(set(pos.values()))<len(pos):continue
            heads={(pos[x]-clock(u))%83 for u,x in first if x in pos}
            if len(heads)>cap:continue
            rev={p:x for x,p in pos.items()}
            bad=False
            for group in components(edges):
                for u in group:
                    if len(D[u])!=1 or next(iter(D[u])) not in pos:continue
                    a=pos[next(iter(D[u]))]-clock(u)
                    for v in group:
                        x=rev.get((a+clock(v))%83)
                        if x is not None and x not in D[v]:bad=True
            if not bad:return 1
        return 0
    v=native(pack(g,83),cap,len(g),10000,out,z,len(z)//3,b"",0)
    assert v==brute()
    return v
if __name__=='__main__':
    cases=schedules()
    assert len(cases)==1231
    tests=[]
    for h in (0,1):
        keys=[planted(h,q) for q in rng.sample(list(cases),12)]
        sample=rng.sample(list(cases),10)+[(4,3,2,1)]
        small=[compare(h,q,cap) for cap in (30,37) for q in sample]
        print(h,Counter(small),flush=True)
        # Independently recompute target counts and test the marginal
        # capacity bound for sampled individual slot additions.
        for j in range(3):
            q=next(q for q,s in schedules().items() if s[j]==5 and len(set(s))==2 and 0 in s)
            raw,n=cuts(data,h,q)
            for _ in range(5):
                H=set(rng.sample(range(83),rng.randrange(21,38)))
                buf=iter(raw)
                for _ in range(n):
                    d=next(buf);goal=next(buf)+256*next(buf);w=next(buf)
                    T={next(buf) for _ in range(w)}
                    cap=sum(min(d,sum((r-t)%83 in H for t in T)) for r in range(83))
                    assert all(sum(min(d,sum((r-t)%83 in H|{i} for t in T)) for r in range(83))<=cap+w for i in rng.sample(range(83),2))
                    assert goal==sum(min(d,len({(i+(0,*q)[i%5])%83 for row in data.values() for i in range(h,len(row)) if row[i]==x and x not in row[h:i]} & T)) for x in range(83))
        tests.append(dict(h=h,pinned=keys,subset=small))
    A.with_name('fresh_load_controls.json').write_text(json.dumps(tests))



