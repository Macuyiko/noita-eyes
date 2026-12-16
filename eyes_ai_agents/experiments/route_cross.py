from route_safe import wt,run,D,C,P as source,ProcessPoolExecutor
from pathlib import Path
import random,json,hashlib
P=Path(__file__)
original=wt.build
off=[4,21,10,17,11,20,12,15]
for a,b in zip(off[::2],off[1::2]):
    for t in (30,60):assert D['W1'][t+a]==D['W1'][t+b]
def jobspec(start,d,plant,edges):
    def custom(rows,dist):
        if plant:
            # Rebuild ciphertext from same flags and root as route_safe, using a safe
            # common nonendpoint head on the required cells. Keep original bits.
            rng=random.Random(2209+start*100+d)
            H={0}
            for h in rng.sample(range(2,82),80):
                if h!=d and h-1 not in H and h+1 not in H:H.add(h)
            root=rng.sample(range(83),83)
            target={x for u,v in edges for x in (u,v)}
            for k,row in zip(D,rows):
                deck=root[:]
                for i in range(len(row)):
                    h=rng.choice(sorted(H));assert row[i]==deck[h]
                    b=rng.choice([z for z in range(2) if ((d-h if z and h in (0,d) else h)-1)%83 not in H])
                    if (k,i+start) in target:row[i]=deck[min(H-{0})]
                    if b:deck[0],deck[d]=deck[d],deck[0]
                    deck=deck[1:]+deck[:1]
        f,card=original(rows,dist)
        ids=[-cl[0] for cl in f if len(cl)==2 and cl[0]<-166 and 1<=cl[1]<=83]
        cells=[(k,i) for k,row in D.items() for i in range(start,len(row))]
        assert len(ids)==len(cells)*83
        R={c:ids[i*83:i*83+83] for i,c in enumerate(cells)}
        for u,v in edges:
            for x,y in zip(R[u],R[v]):f.extend(([-x,y],[x,-y]))
        return f,card
    wt.build=custom
    out=run((start,d,plant))
    if out['status']=='True' and not plant:
        key,H,flags=out['key'];bits=iter(flags);read={}
        for k,row in D.items():
            state=key[:]
            for t in range(start,len(row)):
                read[k,t]=state.index(row[t])
                if next(bits):state[0],state[d]=state[d],state[0]
                state=state[1:]+state[:1]
        assert all(read[u]==read[v] for u,v in edges)
    return out
def test(job):
    return jobspec(*job,[(('W1',30+i),('W1',60+i))for i in off])
if __name__=='__main__':
    with ProcessPoolExecutor(10) as pool:
        out=list(pool.map(test,[(i,d,p) for p in (True,False) for d in range(2,10) for i in (0,1)]))
    files=[C,source,P,Path(wt.__file__)]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw start 0/1 to end; W1[30+i]~W1[60+i]',offsets=off,results=out))+'\n')
