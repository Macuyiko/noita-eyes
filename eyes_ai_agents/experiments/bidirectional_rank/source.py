import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import codec

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def maps_for(panels):
    out = []
    for a,s,e,b,t in WINDOWS:
        pairs = list(zip(panels[a][s:e],panels[b][t:t+e-s]))
        m = dict(pairs)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in pairs)
        out.append(m)
    return out


def legal(panels,blocks):
    classes = {x:b for b,block in enumerate(blocks) for x in block}
    aux = len(blocks)-1
    for row in panels.values():
        normal = [classes[x] for x in row[1:] if classes[x] != aux]
        if any(x == y for x,y in zip(normal,normal[1:])):
            return False
    return True


def plant(seed,shapes):
    rng = random.Random(seed)
    parent = {(name,p):(name,p) for name,length in shapes.items() for p in range(length)}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a,s,e,b,t in WINDOWS:
        for p in range(e-s):
            x,y = root((a,s+p)),root((b,t+p))
            if x != y:
                parent[max(x,y)] = min(x,y)
    values = {x:rng.randrange(80) for x in sorted({root(x) for x in parent})}
    inputs = {name:[values[root((name,p))] for p in range(length)] for name,length in shapes.items()}
    chart = rng.sample(range(83),83)
    initial = {name:list(zip(rng.sample(range(27),27),[rng.randrange(3) for _ in range(27)])) for name in shapes}
    entry = codec.encrypt(inputs['E1'][:34],initial['E1'])[1]
    card_map = list(range(21))+[22,23,21,25,26,24]
    desired = [(card_map[c],(o+int(c == 0))%3) for c,o in entry]
    w1 = desired[:]
    for selector in reversed(inputs['W1'][:34]):
        codec.reverse_step(w1,selector)
    assert codec.encrypt(inputs['W1'][:34],w1)[1] == desired
    initial['W1'] = w1
    panels = {name:[chart[x] for x in codec.encrypt(word,initial[name])[0]] for name,word in inputs.items()}
    maps = maps_for(panels)
    blocks = [sorted(chart[3*j:3*j+3]) for j in range(27)]+[sorted(chart[81:83])]
    truth = []
    for a,s,e,b,t in WINDOWS:
        first = codec.encrypt(inputs[a][:s],initial[a])[1]
        second = codec.encrypt(inputs[b][:t],initial[b])[1]
        p = [-1]*83
        for (ca,oa),(cb,ob) in zip(first,second):
            for k in range(3):
                p[chart[3*ca+(oa+k)%3]] = chart[3*cb+(ob+k)%3]
        p[chart[81]],p[chart[82]] = chart[81],chart[82]
        truth.append(p)
    assert legal(panels,blocks)
    assert all(all(p[x] == y for x,y in m.items()) for p,m in zip(truth,maps,strict=True))
    return {'seed':seed,'chart':chart,'blocks':blocks,'inputs':inputs,'initials':initial,
            'panels':panels,'maps':maps,'relative_actions':truth}


