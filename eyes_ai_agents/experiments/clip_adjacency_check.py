from clip_adjacency_rest import *
M=Path(__file__)
rng=random.Random(2138)
def sha(b):return hashlib.sha256(b).hexdigest()
def plant(data):
    while True:
        S=sorted(rng.sample(range(3,81),5))
        if min(b-a for a,b in zip(S,S[1:]))>=3:break
    ring=rng.sample(range(83),83)
    pos=bytes(ring.index(x) for x in range(83))
    heads={s+p-1:s for s in S for p in (0,1,2)}
    fake={};states=set()
    for k,row in data.items():
        deck=ring[:];r=row[:1]
        for i in range(1,len(row)):
            h=rng.choice(list(heads)) if i>1 else rng.choice(S)
            vis=deck.copy();vis.remove(r[-1]);r.append(vis[h])
            t=heads[h];deck=deck[t:]+deck[:t];states.add(deck.index(r[-1]))
        fake[k]=r
    assert states=={0,1,2}
    e,o=graph(fake)
    assert L.one(e,o,bytes(S),pos)==-3
    assert L.one(e,o,bytes(sorted(-s%83 for s in S)),bytes(-x%83 for x in pos))==-3
    # Draw a new unit of displacement. The graph only requires an
    # arithmetic progression of positions, not physical adjacency.
    a=rng.randrange(1,83)
    norm=pow(a,-1,83)
    SS={s*a%83 for s in S}
    diff={(s+a*t)%83 for s in SS for t in range(-2,3)}
    assert all((pos[y]*a-pos[x]*a)%83 in diff for row in fake.values() for x,y in zip(row[1:],row[2:]))
    assert all((s*norm)%83 in S for s in SS)
    blind=L.one(e,o,bytes(S),None)
    assert blind in (-1,-3)
    return dict(S=S,key=sha(bytes(ring+S)),fake=sha(bytes(sum(fake.values(),[]))),blind=blind)
def oracle(e,S,p):
    # Check all observed edges directly at the supplied rank assignment.
    d={(v+t)%83 for v in S for t in range(-2,3)}
    return all((p[j]-p[i])%83 in d for i in range(83) for j in range(83) if e[83*i+j])
def main():
    data=json.loads(C.read_bytes())['full']
    e,o=graph(data)
    assert sum(e)==843 and sum(e[83*26:83*27])==19
    assert sum(e[83*60+j] and e[83*j+60] for j in range(83))==8
    assert sum(e[83*26+j] or e[83*j+26] for j in range(83))==32
    hist=[]
    for f in (J,K):
        counts={int(k):v for k,v in json.loads(f.with_suffix('.json').read_bytes()).items()}
        assert -3 not in counts
        assert len(f.with_suffix('.bin').read_bytes())==5*counts.get(-1,0)
        hist.append(dict(total=sum(counts.values()),cap=counts.get(-1,0),max_exhausted=max(counts),nodes=sum(k*v for k,v in counts.items() if k>=0)))
    assert hist[0]['total']==math.comb(83,5) and hist[0]['cap']==hist[1]['total'] and hist[1]['cap']==0
    plants=[plant(data) for _ in range(48)]
    ctr=Counter()
    for i in range(80):
        S=bytes(sorted(rng.sample(range(83),5)))
        diff={(s+t)%83 for s in S for t in range(-2,3)}-{0}
        p=rng.sample(range(83),83)
        # Exact circulant and random thinnings thereof.
        e=bytes((p[y]-p[x])%83 in diff and (i%2==0 or rng.random()<0.45) for x in range(83) for y in range(83))
        order=bytes(rng.sample(range(83),83))
        for perm in [p,rng.sample(range(83),83)]:
            feasible=oracle(e,S,perm)
            assert (L.one(e,order,S,bytes(perm))==-3)==feasible
            ctr[str(feasible)]+=1
    print(hist,Counter(v['blind'] for v in plants),ctr)
    files=[C,M,Q,P,J,K,J.with_suffix('.c')]+[f.with_suffix(ext) for f in (J,K) for ext in ('.json','.bin')]
    M.with_suffix('.json').write_text(json.dumps(dict(seed=2138,scope='Raw[1,end), zero based header inclusive, all exposed, no PT or alphabet assumptions. Lag one only.',stats=hist,physical=plants,pinned=ctr,hashes={v.name:sha(v.read_bytes()) for v in files}),indent=1))
if __name__=='__main__':main()
