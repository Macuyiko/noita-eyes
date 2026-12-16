"""Improve the three opening distances with a common deck and fixed class rows."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from joint_key import ROOT, decode


@njit
def scores(deck,rows,lens,special):
    heads = np.zeros((5,49),dtype=np.int64)
    for p in range(5):
        cards = deck.copy()
        pos = np.empty(83,dtype=np.int64)
        for i,c in enumerate(cards):
            pos[c] = i
        for t in range(lens[p]):
            h = (pos[rows[p,t]]-t)%83
            heads[p,t] = h
            if special[h]:
                a,b = cards[t],cards[t+2]
                cards[t],cards[t+2] = b,a
                pos[a],pos[b] = t+2,t
    d1 = np.sum(heads[0,:49]!=heads[1,:49])
    d2 = 0
    for p in range(3):
        for q in range(p):
            d2 += np.sum(heads[p,24:28]!=heads[q,24:28])
    d3 = np.sum(heads[3,:42]!=heads[4,:42])
    near = 0.
    for t in range(20,42):
        dist = abs(heads[3,t]-heads[4,t])
        if dist:
            near += min(dist,83-dist,8)/8.
    return d1,d2,d3, 6*d1+4*d2+d3+0.08*near


@njit
def optimize(initial,rows,lens,special,seed):
    np.random.seed(seed)
    best = initial.copy()
    v = scores(best,rows,lens,special)
    assert v[0]==4 and v[1]==8
    best_cost = v[2]
    for cycle in range(10):
        deck = best.copy()
        cost = scores(deck,rows,lens,special)[3]
        for t in range(20000):
            i,j = np.random.randint(83),np.random.randint(83)
            deck[i],deck[j] = deck[j],deck[i]
            a,b,c,s = scores(deck,rows,lens,special)
            if a==4 and b==8 and c<best_cost:
                best_cost = c
                best = deck.copy()
            temp = 0.05+0.7*(1-t/20000)**2
            if s<=cost or np.random.random()<np.exp((cost-s)/temp):
                cost = s
            else:
                deck[i],deck[j] = deck[j],deck[i]
    return best,best_cost


if __name__=='__main__':
    directory = Path(__file__).parent
    corpus = ROOT/'data/corpus.json'
    seed_file = directory/'stutter_relocation.json'
    key_file = directory/'joint_key.json'
    panels = json.loads(corpus.read_text())['full']
    seeds = json.loads(seed_file.read_text())['results']
    key = json.loads(key_file.read_text())['witness']
    special = np.isin(np.arange(83),key['special'])
    lens = np.array([49,49,28,42,42])
    rows = np.zeros((5,49),dtype=np.int64)
    for i,n in enumerate(['E1','W1','E2','E4','E5']):
        rows[i,:lens[i]] = panels[n][1:1+lens[i]]
    reps = {}
    for raw,seed in seeds.items():
        if seed is None:
            continue
        def check(deck):
            heads = [decode(row[:l],list(deck),2,False,set(key['special'])) for row,l in zip(rows,lens)]
            assert sum(x!=y for x,y in zip(*heads[:2]))==4
            assert sum(heads[i][t]!=heads[j][t] for i in range(3) for j in range(i) for t in range(24,28))==8
            return [i for i,(x,y) in enumerate(zip(*heads[3:]),1) if x!=y]
        assert check(seed['deck'])==seed['reserve_edits']
        deck,cost = optimize(np.array(seed['deck']),rows,lens,special,1383+int(raw))
        edits = check(deck)
        assert len(edits)==cost
        reps[raw] = dict(deck=deck.tolist(),edits=edits)
        print(raw,cost,edits,flush=True)
    files = [corpus,key_file,seed_file,Path(__file__),directory/'joint_key.py']
    report = dict(runs=reps,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
                  coordinates='raw zero-based header-inclusive shared raw1 reset; previously exposed panels fitted')
    Path(__file__).with_suffix('.json').write_text(json.dumps(report))
