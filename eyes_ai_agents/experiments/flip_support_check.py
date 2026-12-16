from flip_support import *
P=Path(__file__)
def feasible(masks,k):
    pool={masks[0]} if masks[0].bit_count()<=k else set()
    for m in masks[1:]:
        if not pool:return False
        options=set()
        for i in range(83):
            options.add(m)
            m=(m>>1)|((m&1)<<82)
        pool={a|b for a in pool for b in options if (a|b).bit_count()<=k}
    return bool(pool)
def plant():
    rng=random.Random(2104)
    for trial in range(18):
        events=[('E2',4),('E2',31),('W1',0)] if trial%2 else [('E4',34),('W4',15),('E2',17)]
        ids={x:i for i,x in enumerate((k,t) for k,row in data.items() for t in range(len(row)))}
        for a,b in w.values():
            u,v=ids[a],ids[b]
            ids={k:u if j==v else j for k,j in ids.items()}
        k=[11,37,60][trial%3];heads=rng.sample(range(1,83),k-1)
        codes={j:rng.choice(heads) for j in set(ids.values())}
        for x in events:codes[ids[x]]=0
        deck=rng.sample(range(83),83);axis=rng.randrange(83)
        rows={}
        for a,row in data.items():
            z=deck[:];rows[a]=[]
            for t in range(len(row)):
                h=codes[ids[a,t]]
                rows[a].append(z[h])
                z=z[1:]+z[:1] if h else [z[(axis-i)%83] for i in range(83)]
        cuts=tuple((a,min(i for b,i in segments(w) if a==b and i>u)) for a,u in events)
        for ev in [events,None]:
            masks=supports(rows,w,[] if ev else cuts,ev)
            assert not bound(masks,k)
            for m in masks:
                assert any(all((v+i)%83 in heads+[0] for v in range(83) if m>>v&1) for i in range(83))
def main():
    plant()
    files=[P.with_name('flip_support_'+s+'.json') for s in ('run','exact')]
    a,b=[json.loads(f.read_bytes()) for f in files]
    for doc in (a,b):
        for name,h in doc['hashes'].items():
            assert sha256((CORPUS if name==CORPUS.name else P.with_name(name)).read_bytes()).hexdigest()==h
    cases=a['results']['2']+a['results']['3']
    extras=[v for v in cases if not v['closed60']]
    assert [ev for v in extras for ev in v['viable']]==[v['events'] for v in b['results']]
    assert all(not feasible(v['masks'],37) for v in cases)
    proofs=[v for v in cases if v['closed60']]+b['results']
    assert all(not feasible(v['masks'],60) for v in proofs)
    print(len(proofs),len(extras),sum(v['checked'] for v in extras))
    P.with_suffix('.json').write_text(json.dumps(dict(seed=2104,plants=18,verified60=len(proofs),verified37=len(cases),coordinates=a['coordinates'],hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files+[P,CORPUS,P.with_name('flip_support.py')]}),indent=1))
if __name__=='__main__':main()
