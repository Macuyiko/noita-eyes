from fresh_slots import *
T=Path(__file__)
def independent(data,h):
    # Explicit graph components in raw positions for the ordinary clock.
    links=[{44:0,46:30,72:40},{47:0,6:5,68:30,41:40},{26:0,16:5,67:30}]
    for x in ([25,64,11,57,80,20,31,65] if h==0 else [25,64,11,57,20,31,65,69]):
        links.append({x:0})
    m=[]
    for group in links:
        origins=set(group.values())
        required={(p-r.index(x,h))%83 for x,p in group.items() for r in data.values() if x in r[h:]}
        m.append([(sum(1<<((x+t)%83) for x in origins),sum(1<<((x+t)%83) for x in required)) for t in range(83)])
    counts=[0]*len(m)
    def visit(i,p,q):
        if i==len(m):return True
        counts[i]+=1
        return any(visit(i+1,p|x,q|y) for x,y in m[i] if not p&x and (q|y).bit_count()<=37)
    assert not visit(1,*m[0][0])
    return counts
def main():
    data=json.loads(C.read_bytes())['full']
    rng=random.Random(2131)
    stats=[]
    for h in (0,1):
        print('independent',h,independent(data,h),flush=True)
        for rep in range(5):
            rename=rng.sample(range(83),83)
            fake={k:[rename[x] for x in r] for k,r in data.items()}
            gs=groups(fake,h,policies(fake)[1])
            assert check(gs,37)[0]==0
        for rep in range(12):
            # Fresh and seen reads both arise in physical clocks.
            phase=[0]+([0]*4 if rep%2 else rng.choices(range(83),k=4))
            t=sum(x*83**i for i,x in enumerate(phase[1:]))
            pts={k:[rng.randrange(37) for x in r] for k,r in data.items()}
            edges=policies(data)[0 if rep%3==0 else 1]
            for g in components(edges):
                y=rng.randrange(37)
                for k,i in g:pts[k][i]=y
            root=rng.sample(range(83),83);H=rng.sample(range(83),37)
            rows={}
            for k,pt in pts.items():
                chart=list(range(83));r=data[k][:h];seen=[]
                for i in range(h,len(pt)):
                    y=chart[root[(H[pt[i]]+i+phase[i%5])%83]]
                    r.append(y)
                    if y not in seen:seen.append(y)
                    if len(seen)>=2:
                        a,b=seen[-2:]
                        chart=[b if x==a else a if x==b else x for x in chart]
                rows[k]=r
            gs=groups(rows,h,edges)
            # Directly verify every component at its real offset.
            for p,s in gs:
                shift=root.index(next(iter(p)))
                assert {(v+shift)%83 for v in evaluate(s,t,83)}<=set(H)
                assert all((root.index(x)-shift)%83 in evaluate([f],t,83) for x,f in p.items())
            v=census(83,gs[:6],37,t,t+1)
            assert v['fits'] or v['unknown']
            stats.append([h,t,v['fits'],hashlib.sha256(bytes(root+H+phase)).hexdigest()])
    tiny=[]
    for n in (5,7):
        for j in range(6):
            def form():return (rng.randrange(n),0,*[rng.randint(-1,1) for i in range(4)])
            g=[({0:form(),1:form()},[form(),form(),form()]),({2:form()},[form(),form()]),({3:form()},[form(),form()])]
            k=rng.randrange(2,n)
            good=sum(oracle(g,t,n,k) for t in range(n**4))
            v=census(n,g,k)
            assert not v['unknown'] and good==v['fits']
            tiny.append((n,k,good))
    files=[C,T,T.with_name('fresh_clock.py')]
    for part in ('fresh_inputs','fresh_inputs_scan','fresh_slots','fresh_positions','fresh_inputs_phase','fresh_inputs_caps','fresh_inputs_deep'):
        files.extend(p for ext in ('.py','.c','.json') if (p:=T.with_name(part+ext)).exists())
    T.with_suffix('.json').write_text(json.dumps(dict(seed=2131,coords='raw h through end all nine, header inclusive zero based, preexposed',plants=stats,small=tiny,checks=[independent(data,h) for h in (0,1)],hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files}),indent=2))
if __name__=='__main__':main()
