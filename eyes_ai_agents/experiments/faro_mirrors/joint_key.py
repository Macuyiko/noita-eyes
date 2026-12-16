"""Physical search on the nine tight fork histories, including a fixed pivot."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from stutter_key import ROOT,paths,placements
from three_way_joint import extension


def step(deck,d,pivot,b):
    r=deck.copy()
    if b:
        r[0],r[d]=r[d],r[0]
    i=int(pivot)
    return r[:i]+r[i+1:]+r[i:i+1]


def decode(row,deck,d,pivot,special):
    out=[]
    for c in row:
        h=deck.index(c)
        out.append(h)
        deck=step(deck,d,pivot,h in special)
    return out


def rewind(row,deck,d,pivot,special):
    if not row:
        return deck
    i=int(pivot)
    ordinary=deck[:i]+deck[-1:]+deck[i:-1]
    for bit in (0,1):
        pred=ordinary.copy()
        if bit:
            pred[0],pred[d]=pred[d],pred[0]
        if (pred.index(row[-1]) in special)==bool(bit):
            answer=rewind(row[:-1],pred,d,pivot,special)
            if answer is not None:
                return answer
    return None


def states(bits,d,pivot):
    r=[list(range(83))]
    for b in bits:
        r.append(step(r[-1],d,pivot,b))
    return r


def add(pins,pairs):
    p=pins.copy()
    for s,c in pairs:
        if p.get(s,c)!=c or (s not in p and c in p.values()):
            return None
        p[s]=c
    return p


def try_key(data,tr,d,pivot,rng,metrics):
    names=['E1','W1','E2']
    forks={t:(x,y) for t,x,y in tr}
    last=max(forks)
    # Only steps through the last fork affect the required relative maps.
    # Choices after it are tried as ordinary moves when fitting the class set.
    for bits in sorted(itertools.product(range(2),repeat=last+1),key=sum):
        right=states(bits,d,pivot)
        pinrows=[(right[t][0],right[t][d],x,y) for t,(x,y) in forks.items()]
        for p0 in placements(pinrows):
            metrics['fork_placements']+=1
            eids=[int(b)^(t in forks) for t,b in enumerate(bits)]
            left=states(eids,d,pivot)
            for thirdbits in itertools.product(range(2),repeat=3):
                third=states(thirdbits,d,pivot)
                charts=(left,right,third)
                # Tightness requires all three inputs equal at raw28, and
                # exactly one equal pair at raw26 or27. Pin these reads first.
                for h in range(83):
                    p1=add(p0,[(s[3][h],data[n][28]) for n,s in zip(names,charts)])
                    if p1 is None:
                        continue
                    metrics['last_head_placements']+=1
                    for t in (1,2):
                        for i,j in itertools.combinations(range(3),2):
                            for g in range(83):
                                p2=add(p1,[(charts[u][t][g],data[names[u]][25+t]) for u in (i,j)])
                                if p2 is None:
                                    continue
                                metrics['pair_placements']+=1
                                for _ in range(3):
                                    spare=sorted(set(range(83))-set(p2.values()))
                                    rng.shuffle(spare)
                                    entry=[p2[v] if v in p2 else spare.pop() for v in range(83)]
                                    on=set()
                                    off=set()
                                    for n,word in zip(names,(eids,bits,thirdbits)):
                                        state=entry
                                        for offset,b in enumerate(word):
                                            head=state.index(data[n][25+offset])
                                            (on if b else off).add(head)
                                            state=step(state,d,pivot,b)
                                    if on&off:
                                        continue
                                    initial=rewind(data['E1'][1:25],entry,d,pivot,on)
                                    if initial is None:
                                        continue
                                    pt=[decode(data[n][1:50],initial,d,pivot,on) for n in names]
                                    distance=sum(x!=y for x,y in zip(pt[0],pt[1]))
                                    window=list(zip(*(r[24:28] for r in pt)))
                                    score=sum(x!=y for r in window for x,y in itertools.combinations(r,2))
                                    if (score,distance)==(8,4):
                                        return dict(initial=initial,special=sorted(on),d=d,pivot=pivot,
                                            window=window,edits=[i+1 for i,(x,y) in enumerate(zip(*pt[:2])) if x!=y])


if __name__=='__main__':
    file=ROOT/'data/corpus.json'
    data=json.loads(file.read_text())['full']
    a,b,c=[data[n][25:29] for n in ('E1','W1','E2')]
    trails=[]
    for tr in paths(data['E1'][1:50],data['W1'][1:50],83,4):
        local=[(t-24,x,y) for t,x,y in tr]
        if extension(a,b,c,local,83)==8:
            trails.append(local)
    rng=random.Random(1379)
    runs=[]
    found=None
    for pivot,d in [(False,1),(False,2),(True,1),(False,81),(False,82)]:
        metrics=dict(fork_placements=0,last_head_placements=0,pair_placements=0)
        for tr in trails:
            found=try_key(data,tr,d,pivot,rng,metrics)
            if found:
                break
        runs.append([pivot,d,metrics])
        print(runs[-1],flush=True)
        if found:
            break
    if found:
        histories={}
        for n,row in data.items():
            hs=decode(row[1:],found['initial'],found['d'],found['pivot'],found['special'])
            deck=found['initial'].copy()
            ct=[]
            for h in hs:
                ct.append(deck[h])
                if h in found['special']:
                    deck[0],deck[found['d']]=deck[found['d']],deck[0]
                deck.append(deck.pop(int(found['pivot'])))
            assert ct==row[1:]
            histories[n]=hs
        found['reserve_distance']=sum(x!=y for x,y in zip(histories['E4'][:42],histories['E5'][:42]))
        found['used_heads']=len(set(itertools.chain.from_iterable(histories.values())))
        found['key_sha256']=hashlib.sha256(json.dumps([found[k] for k in ('initial','special','d','pivot')]).encode()).hexdigest()
    print(None if not found else {k:v for k,v in found.items() if k!='initial'})
    out=dict(witness=found,runs=runs,coords='raw1 shared reset, local fit raw25:29 and pair fit raw1:50; full data previously exposed',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [file,Path(__file__),*[Path(__file__).with_name(n) for n in ('stutter_key.py','three_way_joint.py')]]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
