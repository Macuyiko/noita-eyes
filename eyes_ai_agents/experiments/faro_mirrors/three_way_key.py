"""Fit real rotation/swap rows to the sharp three-panel bound."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from three_way_fork import ROOT
from stutter_key import decode,encrypt


def fit(data,patterns,d,rng):
    n=83
    names=['E1','W1','E2']
    events=list(itertools.product(range(3),repeat=2))
    for pattern in patterns:
        groups=[]
        for t,row in enumerate(pattern):
            for i in set(row):
                groups.append([(p,t) for p,x in enumerate(row) if x==i])
        groups.sort(key=lambda g:-len(g))
        for bits in itertools.product(range(2),repeat=9):
            cls=dict(zip(events,bits))
            if any(len({cls[p,t] for p,t in group})>1 for group in groups if group[0][1]<3):
                continue
            states={}
            for p in range(3):
                s=list(range(n))
                for t in range(4):
                    states[p,t]=s.copy()
                    if t<3 and cls[p,t]:
                        s[0],s[d]=s[d],s[0]
                    s=s[1:]+s[:1]
            for _ in range(2):
                pins={}
                inverse={}
                classes={}
                occupied=set()
                for group in groups:
                    p,t=group[0]
                    choices=list(range(n))
                    rng.shuffle(choices)
                    for h in choices:
                        if (t,h) in occupied or (t<3 and classes.get(h,cls[p,t])!=cls[p,t]):
                            continue
                        pairs=[(states[q,t][h],data[names[q]][25+t]) for q,t in group]
                        if len(dict(pairs))!=len(set(v for u,v in pairs)):
                            continue
                        if any(pins.get(u,v)!=v or inverse.get(v,u)!=u for u,v in pairs):
                            continue
                        occupied.add((t,h))
                        pins.update(pairs)
                        inverse.update((v,u) for u,v in pairs)
                        if t<3:
                            classes[h]=cls[p,t]
                        break
                    else:
                        break
                else:
                    deck=[pins.get(i) for i in range(n)]
                    rest=sorted(set(range(n))-set(pins.values()))
                    rng.shuffle(rest)
                    entry=[rest.pop() if v is None else v for v in deck]
                    special={x for x,b in classes.items() if b}
                    # Undo the common prefix; try either predecessor rule.
                    def rewind(state,t):
                        if t==0:
                            return state
                        undo=state[-1:]+state[:-1]
                        for bit in (0,1):
                            pred=undo.copy()
                            if bit:
                                pred[0],pred[d]=pred[d],pred[0]
                            if (pred.index(data['E1'][t]) in special)==bool(bit):
                                found=rewind(pred,t-1)
                                if found:
                                    return found
                        return None
                    initial=rewind(entry,24)
                    if initial is None:
                        continue
                    heads=[decode(data[p][1:],initial,d,special) for p in names]
                    assert all(encrypt(h,initial,d,special)==data[p][1:] for p,h in zip(names,heads))
                    window=list(zip(*(h[24:28] for h in heads)))
                    score=sum(x!=y for r in window for x,y in itertools.combinations(r,2))
                    assert score==8
                    return dict(initial=initial,special=sorted(special),d=d,window=window,
                                e1_w1_to_raw49=sum(x!=y for x,y in zip(heads[0][:49],heads[1][:49])))


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('three_way_fork.json')
    data=json.loads(path.read_text())['full']
    pats=json.loads(prior.read_text())['joint']['patterns']
    rng=random.Random(1378)
    # Try nearby swap endpoints, since three labels meeting at one head
    # after three moves requires overlap among the three transported pairs.
    found=None
    for d in (1,2,81,82):
        found=fit(data,pats,d,rng)
        if found:
            break
    if found:
        found['key_sha256']=hashlib.sha256(json.dumps([found['initial'],found['special'],found['d']]).encode()).hexdigest()
    previous=Path(__file__).with_name('stutter_key.json')
    r=json.loads(previous.read_text())['witness']
    hs=[decode(data[p][1:29],r['initial'],r['d'],r['special'])[24:] for p in ('E1','W1','E2')]
    old_score=sum(x!=y for row in zip(*hs) for x,y in itertools.combinations(row,2))
    print(old_score,{k:v for k,v in found.items() if k!='initial'} if found else None)
    output=dict(physical=found,old_key_score=old_score,coords='raw1 shared start and raw25:29 fit; all exposed',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,prior,previous,Path(__file__),Path(__file__).with_name('stutter_key.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
