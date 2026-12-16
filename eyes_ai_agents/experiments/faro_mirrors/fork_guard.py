"""Forced reads before/after pinned fork cards encounter the two swap slots."""
from collections import Counter
import hashlib
import itertools
import json
import random
from pathlib import Path
from joint_key import ROOT, add, decode, extension, paths, placements, states, step
from guarded_wheel import guarded


def forced(pins,charts,words,rows):
    pos={c:x for x,c in pins.items()}
    active=set()
    classes={}
    for row,chart,word in zip(rows,charts,words):
        for t,state in enumerate(chart):
            c=row[25+t]
            if c in pos:
                h=state.index(pos[c])
                active.add(h)
                if t<len(word):
                    classes.setdefault(h,set()).add(word[t])
        for c,x in pos.items():
            h=chart[-1].index(x)
            for t in range(25+len(word),len(row)):
                if row[t]==c:
                    active.add(h)
                if h in (0,2):
                    break
                h=(h-1)%83
            h=x
            for t in range(24,0,-1):
                if h in (1,82):
                    break
                h=(h+1)%83
                if row[t]==c:
                    active.add(h)
    return active,classes


def qualifies(active,classes):
    if not guarded(active,2,83):
        return False
    for h,bits in classes.items():
        if len(bits)>1:
            return False
        b=next(iter(bits))
        dest=(2-h if b and h in (0,2) else h)-1
        if dest%83 in active:
            return False
    return True


def plants():
    rng=random.Random(1388)
    for _ in range(40):
        heads=set()
        for x in rng.sample(range(83),83):
            if guarded(heads|{x},2,83):
                heads.add(x)
        special=set()
        for h in heads:
            bits=[b for b in (0,1) if ((2-h if b and h in (0,2) else h)-1)%83 not in heads]
            if rng.choice(bits):
                special.add(h)
        start=rng.sample(range(83),83)
        state=start.copy()
        prefix=[-1]
        for h in rng.choices(sorted(heads),k=24):
            prefix.append(state[h])
            state=step(state,2,False,h in special)
        pins={x:state[x] for x in rng.sample(range(83),32)}
        cs,words,rows=[],[],[]
        for length in (11,11,3):
            panel=state.copy()
            row=prefix.copy()
            moves=rng.choices(sorted(heads),k=93)
            for h in moves:
                row.append(panel[h])
                panel=step(panel,2,False,h in special)
            bits=[int(h in special) for h in moves[:length]]
            rows.append(row)
            words.append(bits)
            cs.append(states(bits,2,False))
        active,classes=forced(pins,cs,words,rows)
        assert active<=heads and qualifies(active,classes)
        assert all(bits=={int(h in special)} for h,bits in classes.items())


if __name__=='__main__':
    plants()
    path=ROOT/'data/corpus.json'
    data=json.loads(path.read_text())['full']
    rows=[data[n] for n in ('E1','W1','E2')]
    directory=Path(__file__).parent
    geo=directory/'joint_spacing.json'
    keyfile=directory/'joint_key.json'
    early=json.loads(geo.read_text())['early_trails']
    key=json.loads(keyfile.read_text())['witness']
    special=set(key['special'])
    known=key['initial']
    for h in decode(rows[0][1:25],known,2,False,special):
        known=step(known,2,False,h in special)
    knownbits=[tuple(int(h in special) for h in decode(row[25:28],known,2,False,special)) for row in rows]
    knownheads=set(h for row in rows for h in decode(row[1:],key['initial'],2,False,special))
    words=list(itertools.product(range(2),repeat=3))
    charts={w:states(w,2,False) for w in words}
    counts=Counter()
    trails=[]
    for tr in paths(rows[0][1:50],rows[1][1:50],83,4):
        local=[(t-24,x,y) for t,x,y in tr]
        if extension(*(row[25:29] for row in rows),local,83)==8:
            trails.append(local)
    assert len(trails)==9
    def extend_case(p,words3,early_forks,control):
        for trail in trails:
            if {t:(x,y) for t,x,y in trail if t<3}!=early_forks:
                continue
            forks={t:(x,y) for t,x,y in trail}
            for tail in itertools.product(range(2),repeat=max(forks)-2):
                w=words3[1]+tail
                l=tuple(b^(i in forks) for i,b in enumerate(w))
                right=states(w,2,False)
                later=[(right[t][0],right[t][2],x,y) for t,(x,y) in forks.items() if t>=3]
                for extra in placements(later):
                    complete=add(p,extra.items())
                    if complete is None:
                        continue
                    cs=[states(l,2,False),right,charts[words3[2]]]
                    hist=[l,w,words3[2]]
                    active,classes=forced(complete,cs,hist,rows)
                    if control:
                        real=tuple(int(h in special) for h in decode(rows[1][25:25+len(w)],known,2,False,special))
                        if real==w and all(known[x]==c for x,c in complete.items()):
                            assert active<=knownheads
                            counts['known_full']+=1
                    else:
                        counts['full_pins']+=1
                        if guarded(active,2,83):
                            counts['full_guardable_heads']+=1
                        if qualifies(active,classes):
                            counts['full_survives']+=1
    for tr in early:
        forks={t:(x,y) for t,x,y in tr}
        for w in words:
            l=tuple(b^(i in forks) for i,b in enumerate(w))
            right=charts[w]
            pinrows=[(right[t][0],right[t][2],x,y) for t,(x,y) in forks.items()]
            for pins in placements(pinrows):
                for e in words:
                    histories=[l,w,e]
                    cs=[charts[v] for v in histories]
                    for h in (1,82):
                        p=add(pins,[(s[3][h],row[28]) for s,row in zip(cs,rows)])
                        if p is None:
                            continue
                        for t in (1,2):
                            for i,j in itertools.combinations(range(3),2):
                                for g in range(83):
                                    final=add(p,[(cs[v][t][g],rows[v][25+t]) for v in (i,j)])
                                    if final is None:
                                        continue
                                    counts['pin_cases']+=1
                                    active,classes=forced(final,cs,histories,rows)
                                    if histories==knownbits and all(known[x]==c for x,c in final.items()):
                                        counts['known']+=1
                                        assert active<=knownheads and all(bits=={int(x in special)} for x,bits in classes.items())
                                        extend_case(final,histories,forks,True)
                                    if guarded(active,2,83):
                                        counts['guardable_heads']+=1
                                    if qualifies(active,classes):
                                        counts['survives']+=1
                                        extend_case(final,histories,forks,False)
    assert counts['known_full']
    files=[path,geo,keyfile,Path(__file__),directory/'joint_key.py',directory/'guarded_wheel.py']
    result=dict(counts=dict(counts),coords='raw header-inclusive; raw1 common reset; E1/W1/E2 shared deck before raw25',
                hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
    print(result['counts'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
