"""Necessary slot geometry for simultaneous E1/W1 and three-panel optima."""
import hashlib
import itertools
import json
from pathlib import Path
from joint_key import ROOT,add,states,extension,paths,placements


def triple_heads(n,d):
    def source(h,bits):
        for bit in reversed(bits):
            h=(h+1)%n
            if bit and h in (0,d):
                h=d if h==0 else 0
        return h
    return [h for h in range(n) if len({source(h,w) for w in itertools.product(range(2),repeat=3)})>=3]


def necessary(data,early,d,slots):
    names=['E1','W1','E2']
    possible=set()
    loose=set()
    for trail in early:
        forks={t:(x,y) for t,x,y in trail}
        for w in itertools.product(range(2),repeat=3):
            right=states(w,d,False)
            left=states([int(b)^(i in forks) for i,b in enumerate(w)],d,False)
            pinrows=[(right[t][0],right[t][d],x,y) for t,(x,y) in forks.items()]
            for p0 in placements(pinrows):
                for e in itertools.product(range(2),repeat=3):
                    third=states(e,d,False)
                    charts=[left,right,third]
                    for h in slots:
                        p1=add(p0,[(s[3][h],data[n][28]) for n,s in zip(names,charts)])
                        if p1 is None:
                            continue
                        loose.add(h)
                        # At a minimum exactly one pair agrees at 26 or 27.
                        if any(add(p1,[(charts[u][t][g],data[names[u]][25+t]) for u in (i,j)]) is not None
                               for t in (1,2) for i,j in itertools.combinations(range(3),2) for g in range(83)):
                            possible.add(h)
    return dict(triple_and_early_pin=sorted(loose),also_middle_pair=sorted(possible))


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    a,b,c=[rows[p][25:29] for p in ('E1','W1','E2')]
    early=set()
    for tr in paths(rows['E1'][1:50],rows['W1'][1:50],83,4):
        local=[(t-24,x,y) for t,x,y in tr]
        if extension(a,b,c,local,83)==8:
            early.add(tuple(q for q in local if q[0]<3))
    geo={d:triple_heads(83,d) for d in range(1,83)}
    result={d:necessary(rows,early,d,h) for d,h in geo.items() if h}
    print(result,flush=True)
    keypath=Path(__file__).with_name('joint_key.json')
    key=json.loads(keypath.read_text())['witness']
    assert key['window'][-1][0] in result[key['d']]['also_middle_pair']
    out=dict(three_step_geometry=geo,early_tight_filter=result,early_trails=sorted(early),coords='slots 0..82, swap0/d before left rotation; raw25:29',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,keypath,Path(__file__),Path(__file__).with_name('joint_key.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
