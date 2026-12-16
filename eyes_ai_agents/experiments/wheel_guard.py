from trigger_physical import *
def controls(data):
    rng=random.Random(2091)
    deck=rng.sample(range(83),83)
    for a in range(83):
        rotated=deck[(1+(a==0)):]+deck[:(1+(a==0))]
        for b in range(83):
            assert (deck[a]==rotated[b])==(b==(a-1-(a==0))%83)
    out=[]
    for gap,maximum in [(3,12),(2,12),(3,150),(2,150)]:
        allowed=[0,2,82]+rng.sample(list(range(4,81,2)),34)
        for a in allowed:
            physical=deck[2:]+deck[:2] if a==0 else deck[1:]+deck[:1]
            assert all(deck[a]!=physical[b] for b in allowed)
        sample={};edges=[]
        for k,row in data.items():
            physical=deck[:]
            sample[k]=[0]
            nxt=rng.randint(1,min(12,maximum))
            last={}
            for i in range(1,len(row)):
                h=rng.choice(allowed[1:]) if i!=nxt else 0
                sample[k].append(physical[h])
                if h in last:edges.append(((k,last[h]),(k,i)))
                last[h]=i
                if h==0:nxt+=rng.randint(gap,min(maximum,20))
                advance=1+int(h==0)
                physical=physical[advance:]+physical[:advance]
        res=solve((sample,edges,gap,maximum,10000,False,'cadical195'),pinned=deck)
        assert res['ranks']==[deck.index(i) for i in range(83)]
        out.append(dict(gap=gap,maximum=maximum,key=deck,heads=allowed,plant=sha256(json.dumps(sample).encode()).hexdigest(),result=res))
    sample={};edges=[]
    for k in data:
        physical=deck[:];sample[k]=[0];last={}
        for i in range(1,43):
            u=0 if i%6==0 else rng.choice([82,2,4,6,8,10,12])
            if u in last:edges.append(((k,last[u]),(k,i)))
            last[u]=i
            sample[k].append(physical[u])
            advance=1+int(u==0)
            physical=physical[advance:]+physical[:advance]
    res=solve((sample,edges,3,12,100000,False,'cadical195'))
    assert res['status']=='True'
    out.append(dict(plant=sha256(json.dumps(sample).encode()).hexdigest(),result=res))
    save('controls',out)
def save(name,result):
    p=Path(__file__)
    files=[p,CORPUS,p.with_name('trigger_physical.py'),p.with_name('trigger_shortcut_audit.json'),p.with_name('paperclip_hidden_predecessor.py'),p.with_name('paperclip_three_distances.py')]
    p.with_name('wheel_guard_'+name+'.json').write_text(json.dumps(dict(seed=2091,coordinates='raw zero-based header-inclusive common raw1',result=result,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
def run(case):
    gap,maximum,use_ties,cap,proof=case
    data=json.loads(CORPUS.read_bytes())['full']
    e=sum(ties(data).values(),[])
    assert len(e)==60
    result=solve((data,e if use_ties else [],gap,maximum,cap,use_ties and maximum==12,'cadical195'),proof)
    save(f'{gap}_{maximum}_{int(use_ties)}',dict(ties=60*int(use_ties),result=result))
if __name__=='__main__':
    controls(json.loads(CORPUS.read_bytes())['full'])
    with ProcessPoolExecutor(4) as ex:
        for fut in [ex.submit(run,x) for x in [(3,12,False,300000,True),(2,12,True,1250000,False),(3,150,False,500000,False),(2,12,False,500000,False)]]:fut.result()
