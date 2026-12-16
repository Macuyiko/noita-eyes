"""One-cell alignment reveals the one-swap clock; test a three-cell alignment."""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def history(cards):
    top=cards[1]
    pos={x:x for x in range(83) if x!=top}
    reads={}
    codebooks={}
    for t,c in enumerate(cards[2:],2):
        codebooks[t]={v:k for k,v in pos.items()}
        q=pos.pop(c)
        reads[t]=q
        pos[top]=q
        top=c
    return reads,codebooks


def swapped(x,a,b):
    return b if x==a else a if x==b else x


def run(rows,start,end,skip):
    a,_=history(rows['E4'])
    b,_=history(rows['E5'])
    c,book=history(rows['W4'])
    tokens=set(book[2])
    forecasts=[]
    conflicts=[]
    for t in range(start+skip,end-2):
        reachable={a[t]}
        for i in range(t,t+3):
            x,y=a[i],b[i+1]
            if x!=y:
                reachable={swapped(q,x,y) for q in reachable}
            elif reachable-{x}:
                # Any transposition avoiding x, or no movement.
                reachable=(tokens-{x}) | (reachable & {x})
        candidates=sorted(book[t+3][q] for q in reachable)
        observed=rows['W4'][t+3]
        forecasts.append(dict(source=t,target=t+3,candidates=candidates,observed=observed))
        if c[t+3] not in reachable:
            conflicts.append(t)
    # Dropping one E4/E5 premise can repair the three tests containing its step.
    # Dropping a single W4 premise repairs only its own test. Each conflict
    # therefore requires hitting the interval [t,t+2] (a point t can stand for
    # dropping its W4 premise). Earliest finishing interval greedy is optimal.
    hits=[]
    disjoint=[]
    for t in conflicts:
        if not hits or hits[-1]<t:
            hits.append(t+2)
            disjoint.append(t)
    return dict(forecasts=forecasts,impossible=len(conflicts),singleton=sum(len(f['candidates'])==1 for f in forecasts),
                disjoint_conflict_starts=disjoint,minimum_hits_of_certificates=len(hits))


def calibration():
    rng=random.Random(1369)
    single=0
    for _ in range(50):
        master=rng.sample(range(83),83)
        heads=[rng.randrange(82) for _ in range(70)]
        swaps=[rng.sample(range(82),2) for _ in heads]
        rows={}
        for p,offset in [('E4',0),('E5',1),('W4',3)]:
            deck=master.copy()
            row=[0,deck[0]]
            for t,(u,v) in enumerate(swaps):
                h=heads[t-offset] if t>=offset else rng.randrange(82)
                deck[0],deck[h+1]=deck[h+1],deck[0]
                row.append(deck[0])
                deck[u+1],deck[v+1]=deck[v+1],deck[u+1]
            rows[p]=row
        r=run(rows,8,58,0)
        single+=r['singleton']
        assert not r['impossible']
    # Force swaps that move the chosen read slot every time. This exercises
    # determined, nontrivial predictions far more frequently than uniform swaps.
    for _ in range(8):
        master=rng.sample(range(83),83)
        h=[rng.randrange(82) for _ in range(72)]
        moves=[(x,(x+rng.randrange(1,82))%82) for x in h]
        rows={}
        for p,delay in [('E4',0),('E5',1),('W4',3)]:
            deck=master.copy()
            row=[0,deck[0]]
            for t,(u,v) in enumerate(moves):
                x=h[t-delay] if t>=delay else 0
                deck[0],deck[x+1]=deck[x+1],deck[0]
                row.append(deck[0])
                deck[u+1],deck[v+1]=deck[v+1],deck[u+1]
            rows[p]=row
        r=run(rows,8,58,0)
        assert not r['impossible'] and r['singleton']==48
    return single


if __name__=='__main__':
    sparse_singletons=calibration()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    rng=random.Random(1366)
    control={}
    labels=[v for v in range(83) if v!=66]
    for p,row in rows.items():
        rename=dict(zip(labels,rng.sample(labels,len(labels))))
        rename[66]=66
        control[p]=[rename[x] for x in row]
    result={label:{'trimmed':run(data,68,98,1),'full':run(data,68,98,0)} for label,data in
            [('actual',rows),('control',control)]}
    result.update(coords='raw2:end following shared raw1 top, zero-based; forecast uses actual W4 prefix',
                  calibration=dict(uniform_plants=50,uniform_singletons=sparse_singletons,targeted_plants=8),
                  hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (path,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
    for p in ('actual','control'):
        for name,r in result[p].items():
            print(p,name,len(r['forecasts']),r['singleton'],r['impossible'],r['disjoint_conflict_starts'])
