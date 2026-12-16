"""N833 direct construction from paired undos in the D-cycle at raw25."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import numpy as np
from numba import njit

root = Path(__file__).resolve().parents[1]


def pairs(word):
    a,b,c,d = word
    return [((a,b),(c,d)),((a,c),(b,d)),((a,d),(b,c))]


def chains(edges):
    succ,pred = dict(edges),dict((b,a) for a,b in edges)
    if len(succ)!=len(set(edges)) or len(pred)!=len(succ):
        return []
    out = []
    for a in set(succ)-set(pred):
        path = [a]
        while path[-1] in succ:
            path.append(succ[path[-1]])
        out.append(path)
    return out if sum(len(p)-1 for p in out)==len(succ) else []


@njit
def score(order,e,w):
    inv = np.empty(83,np.int64)
    for j in range(83):
        inv[order[j]]=j
    total = 0.
    for mode in range(3):
        deck = order.copy()
        pos = inv.copy()
        row = e if mode<2 else w
        for step in range(24 if mode==0 else (25 if mode==1 else 12)):
            t = -step-1 if mode==0 else step
            c = row[t+25]
            i = pos[c]
            j = (i-1)%83 if mode==0 else (i+1)%83
            h = ((j if mode==0 else i)*33+t*8)%83
            if h>=41:
                total += 1+0.035*min(h-40,83-h)
            other = deck[j]
            deck[i],deck[j] = other,c
            pos[c],pos[other] = j,i
            if mode and t==3:
                total += 2*np.count_nonzero(deck!=order)
            if mode and t==7:
                bridge = deck.copy()
            if mode and t==11:
                total += 2*np.count_nonzero(deck!=bridge)
    return total


@njit
def search(groups,sizes,e,w,seed,steps):
    np.random.seed(seed)
    blocks = np.random.permutation(len(sizes))
    order = np.empty(83,np.int64)
    owner = np.empty(83,np.int64)
    head = np.empty(len(sizes),np.int64)
    t = 0
    for k in blocks:
        head[k] = t
        for j in range(sizes[k]):
            order[t],owner[t] = groups[k,j],k
            t += 1
    val = score(order,e,w)
    best = val
    bestorder = order.copy()
    for step in range(steps):
        k = np.random.randint(len(sizes))
        i = head[k]
        j = np.random.randint(83)
        m = sizes[k]
        if any_bad(owner,sizes,j,m):
            continue
        nxt = order.copy()
        for d in range(m):
            a,b = (i+d)%83,(j+d)%83
            nxt[a],nxt[b] = order[b],order[a]
        v = score(nxt,e,w)
        temp = 0.045 + 0.7*(1-step/steps)**2
        if v<=val or np.random.random()<math.exp((val-v)/temp):
            for d in range(m):
                a,b=(i+d)%83,(j+d)%83
                head[owner[b]]=a
                owner[a],owner[b]=owner[b],owner[a]
            head[k]=j
            val,order=v,nxt
            if v<best:
                best,bestorder = v,order.copy()
                if best==0:
                    break
    return best,bestorder


@njit
def any_bad(owner,sizes,j,m):
    for d in range(m):
        if sizes[owner[(j+d)%83]]!=1:
            return True
    return False


def replay(order,rows):
    # Convert the raw25 D-circle to an ordinary physical deck, then invert the prefix.
    deck = [0]*83
    for j,c in enumerate(order):
        deck[j*33%83]=int(c)
    for c in rows['E1'][1:25][::-1]:
        deck = deck[8:]+deck[:8]
        j = deck.index(c)
        i = (j-33)%83
        deck[i],deck[j]=deck[j],deck[i]
    key = deck.copy()
    tapes = {}
    states = {}
    for n in ('E1','W1'):
        deck = key.copy()
        tape = []
        for t in range(1,50):
            if t in (25,29,33,37):
                states[n,t]=deck.copy()
            c = rows[n][t]
            i = deck.index(c)
            assert i<41
            tape.append(i)
            j = (i+33)%83
            deck[i],deck[j]=deck[j],deck[i]
            deck = deck[-8:]+deck[:-8]
        tapes[n]=tape
    for n in tapes:
        for t in (25,33):
            before=states[n,t]
            assert states[n,t+4]==before[-32:]+before[:-32]
    for t in (25,29,33,37):
        assert states['E1',t]==states['W1',t]
    return dict(deck=key,heads=tapes,key_hash=hashlib.sha256(bytes(key)).hexdigest())


if __name__=='__main__':
    source = root/'data/corpus.json'
    rows = json.loads(source.read_bytes())['full']
    e,w = (np.array(rows[n]) for n in ('E1','W1'))
    options=[]
    for p in itertools.product(*(pairs(r[t:t+4]) for t in (25,33) for r in (e,w))):
        paths = chains(sum(p,()))
        if paths:
            options.append(paths)
    rng = np.random.default_rng(1962001)
    nearest = 999
    solution = None
    scores = []
    for attempt in range(60):
        paths = options[rng.integers(len(options))]
        rest = set(range(83))-set(sum(paths,[]))
        blocks = paths+[[x] for x in sorted(rest)]
        groups = np.zeros((len(blocks),max(map(len,blocks))),dtype=np.int64)
        for k,b in enumerate(blocks):
            groups[k,:len(b)] = b
        val,order = search(groups,np.array(list(map(len,blocks))),e,w,1962001+attempt,30000)
        scores.append(val)
        if val<nearest:
            nearest=val
            print(attempt,nearest,flush=True)
        if val==0:
            solution=replay(order,rows)
            break
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(solution=solution,scores=scores,
        valid_patterns=len(options),coordinates='E1/W1 raw[1,50), N833, previously exposed. No held-out cells fitted.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))}),indent=1))
