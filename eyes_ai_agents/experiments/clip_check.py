from clip_opposite import *
Z=Path(__file__)
rng=random.Random(2134)
def exact(e,h):
    d=[0,1] if not h&1 else [1000,1]
    for i in range(1,82):
        d=[1000 if h>>i&1 else d[1] if e>>i&1 else min(d),1+min(d)]
    return min(d)
def simulate(rows,ranks,s,q):
    circle=sorted(range(83),key=ranks.__getitem__)
    res={}
    for k,row in rows.items():
        for i in range(1,len(row)):
            a=clock(s,q,i)
            deck=circle[a:]+circle[:a]
            deck.remove(row[i-1])
            res[k,i]=deck.index(row[i])
    return res
def plant(case,w=None):
    s,q=case
    if w is None:
        circle=rng.sample(range(83),83)
        ranks=[circle.index(x) for x in range(83)]
        H=rng.sample(range(82),37)
        rows={}
        for k,r in data.items():
            seq=r[:1]
            for i in range(1,len(r)):
                t=clock(s,q,i)
                seq.append([x for x in circle[t:]+circle[:t] if x!=seq[-1]][rng.choice(H)])
            rows[k]=seq
    else:
        ranks=[(x+s)%83 for x in w['ranks']];rows=data;H=w['heads']
    slots=simulate(rows,ranks,s,q)
    assert set(slots.values())==set(H)
    rev=simulate(rows,[82-r for r in ranks],*reverse(s,q))
    assert all(rev[u]==81-y for u,y in slots.items())
    if w is None:
        groups_by_head=defaultdict(list)
        for u,i in slots.items():groups_by_head[i].append(u)
        pool=set(range(83));pairs=[]
        for g in gs:
            seen=set()
            for u in rng.sample(list(slots),len(slots)):
                a,i=u
                x=rows[a][i]
                if (not seen and x not in pool) or (seen and x not in seen):continue
                for v in groups_by_head[slots[u]]:
                    b,t=v;y=rows[b][t]
                    if y==x or y not in pool:continue
                    seen.update([x,y]);pool-=seen
                    pairs.append((u,v))
                    if len(seen)==len(g[0]):break
                if len(seen)==len(g[0]):break
            assert len(seen)==len(g[0])
        while len(pairs)<60:pairs.append(rng.choice(pairs))
    else:pairs=es
    assert all(slots[u]==slots[v] for u,v,*_ in pairs)
    blocks=[]
    for g in sorted(graph(rows,pairs),key=lambda g:-len(g[0])):
        labels=g[0]
        real=tuple((ranks[x]-ranks[labels[0]])%83 for x in labels)
        assert real in set(shapes(g,s,q))
        blocks.append(pack(labels,[real],fields(rows,pairs,labels)))
    assert len(blocks)==7
    orig=bytes(clock(s,q,t) for t in range(160))
    v=scan(b''.join(blocks),orig,len(H),7,10000000)
    assert v[0]==1,v
    return dict(s=s,q=q,keysha=hashlib.sha256(bytes(ranks+list(H)+[s]+list(q))).hexdigest(),nodes=v[1])
if __name__=='__main__':
    for i in range(5000):
        e=rng.getrandbits(81)<<1;h=rng.getrandbits(82)&rng.getrandbits(82)
        if i%2:h=0
        if i==0:e=(1<<82)-2
        args=[ct.c_uint64(x) for x in (e,e>>64,h,h>>64)]
        assert lib.cost(*args)==exact(e,h)
    old=Z.with_name('paperclip_alphabet_witness.json')
    w=json.loads(old.read_bytes())['best']
    prior=plant((w['rate'],[0]*5),w)
    plants=[plant(x) for x in rng.sample(json.loads(A.with_suffix('.json').read_bytes()),32)]
    opp=json.loads(F.with_suffix('.json').read_bytes())
    assert len(opp)==1352 and all(r[2]==0 for r in opp)
    assert {(s,tuple(q)) for s,q,*_ in opp}=={(s,tuple(q)) for s,q in json.loads(A.with_suffix('.json').read_bytes()) if s>41}
    files=[C,old,Z,P,Q]
    for v in [A,B,J,R,F,Z.with_name('clip_five_scan.py')]:
        files.extend(p for ext in ('.py','.json','.c') if (p:=v.with_suffix(ext)).exists())
    Z.with_suffix('.json').write_text(json.dumps(dict(seed=2134,coords='raw[1,end), zero based header inclusive, header hidden first. All nine exposed.',prior=prior,plants=plants,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
    print(prior,len(plants),max(p['nodes'] for p in plants))

