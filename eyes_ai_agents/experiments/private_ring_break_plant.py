"""Replay the exact 60 designated cell pairs with one jump on synthetic panels."""
from private_ring_break import *
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    cells={c for es in e.values() for edge in es for c in edge}
    rng=random.Random(2088)
    out={}
    for dirty,cut in [('W1',61),('E2',70),('E4',50),('W4',105)]:
        for attempt in range(500):
            jump=rng.randrange(1,83)
            y=rng.randrange(83)
            x=(19-2*y+jump*(dirty=='W1')+2*jump*(dirty=='E4'))%83
            z=rng.randrange(83)
            phase={k:rng.randrange(83) for k in data}
            phase.update(W1=0,E2=x,E4=z,W4=(z+y)%83)
            def time_at(k,t):return (phase[k]+t-1+jump*(k==dirty and t>=cut))%83
            bs=components({(data[a][i],data[b][j],time_at(b,j)-time_at(a,i)) for es in e.values() for (a,i),(b,j) in es})
            if any(83 not in lens for _,lens in bs):continue
            groups=sorted([g for g,_ in bs],key=lambda g:-len(g))
            slots={};heads=set()
            for g in groups:
                possible=[]
                for s in R:
                    p={v:(r+s)%83 for v,r in g.items()}
                    if set(p.values())&set(slots.values()):continue
                    h=heads|{(p[data[k][t]]-time_at(k,t))%83 for k,t in cells if data[k][t] in p}
                    possible.append((len(h),rng.random(),h,p))
                if not possible:break
                _,_,heads,p=min(possible)
                slots.update(p)
            else:
                if len(heads)<=37:break
        else:raise ValueError(dirty)
        free=sorted(set(R)-set(slots.values()))
        rng.shuffle(free)
        for v in R:
            if v not in slots:slots[v]=free.pop()
        deck=sorted(slots,key=slots.get)
        allowed=sorted(heads|set(rng.sample(sorted(set(R)-heads),37-len(heads))))
        plant={k:[0]+[data[k][t] if (k,t) in cells else deck[(time_at(k,t)+rng.choice(allowed))%83] for t in range(1,len(row))] for k,row in data.items()}
        def read(c):
            k,t=c
            return (slots[plant[k][t]]-time_at(k,t))%83
        assert all(read(a)==read(b) and read(a) in allowed for es in e.values() for a,b in es)
        clean={k:v for k,v in plant.items() if k!=dirty}
        assert fit(chart(clean,slots,x,y),37)
        # Compare against case generator on the same designated ties.
        def norm(gs):return [{v:r%83 for v,r in g.items()} for g in gs]
        assert any(norm(gs)==norm(groups) and (dirty in ('E2','W1') or xx==x) and (dirty in ('E4','W4') or yy==y) for gs,xx,yy in cases(data,dirty))
        out[dirty]=dict(deck=deck,phase=phase,cut=cut,jump=jump,allowed=allowed,plant_sha256=sha256(json.dumps(plant).encode()).hexdigest())
        print(dirty,attempt,len(heads),flush=True)
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2088,coordinates='raw zero-based header-inclusive',controls=out,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,p.with_name('private_ring_break.py')]}),indent=1))

if __name__=='__main__':main()
