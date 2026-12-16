from flip_exact import *
from itertools import product
p=Path(__file__)
def controls(e):
    rng=random.Random(2103)
    for trial in range(12):
        deck=rng.sample(range(83),83)
        axis=rng.randrange(83)
        ids={x:i for i,x in enumerate((k,t) for k,row in data.items() for t in range(len(row)))}
        for a,b in e.values():
            u,v=ids[a],ids[b]
            ids={k:u if j==v else j for k,j in ids.items()}
        events=[(('E2',4),('E2',31)),(('E2',2),('W1',5)),(('E4',25),('W4',15))][trial%3]
        codes={j:rng.randrange(1,38) for j in set(ids.values())}
        for x in events:codes[ids[x]]=0
        rows={}
        for k,row in data.items():
            z=deck[:];rows[k]=[]
            for t in range(len(row)):
                h=codes[ids[k,t]]
                rows[k].append(z[h])
                z=z[1:]+z[:1] if h else [z[(axis-i)%83] for i in range(83)]
        cuts=tuple((a,min(i for k,i in segments(e) if k==a and i>u)) for a,u in events)
        signs=[-1,1 if events[0][0]==events[1][0] else -1]
        assert ok(rows,e,cuts,signs,events)
        replay(rows,e,events,dict(deck=deck,axis=axis))
        if trial<3:assert solve(rows,e,events)
def main():
    e=w|{('H3',28):o['H3',28]}
    controls(e)
    weak=[run(w,n,data) for n in range(3)]
    plus=[run(e,n,data) for n in range(3)]
    assert not any(v['kept'] for v in weak[:2]+plus)
    d=physical(data,w,weak[2]['kept'])
    events=d['survivors'][0]
    key=solve(data,w,events)
    assert key
    out=dict(weak=weak,plus=plus,placements=d,events=events,key=key,key_hash=sha256(json.dumps(key).encode()).hexdigest(),windows=WINDOWS,coordinates='raw zero-based header-inclusive. Cuts at first tied endpoint after event.',controls=12,seed=2103,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS]+[p.with_name(f+'.py') for f in ['flip_cuts','flip_physical','flip_exact','rotation_lower','paperclip_three_distances']]})
    print(events,key['used'],flush=True)
    relaxed={}
    for signs in product([-1,1],repeat=2):
        kept=[cuts for cuts in combinations_with_replacement(segments(e),2) if ok(data,e,cuts,signs)]
        relaxed[str(signs)]=kept
        print(signs,len(kept),flush=True)
    out['free_signs']=relaxed
    p.with_suffix('.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':main()
