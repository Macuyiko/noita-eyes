"""Consequences of same-tick opening copies under a shared arbitrary time-only clock."""
import json
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random

import numpy as np
from scipy.optimize import linear_sum_assignment

here = Path(__file__).parent
source = here.parent / "data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
groups = [(["E1","W1","E2"],24),(["E4","W4","E5"],20)]
pins = {n:{} for n in rows}
anchor_count = 0
for names,k in groups:
    for t in range(1,k+1):
        cs = {rows[n][t] for n in names}
        assert len(cs)==1
        c = cs.pop()
        if c not in pins[names[0]]:
            for n in names:
                pins[n][c] = anchor_count
            anchor_count += 1

sites = {(n,c):{t for t in range(1,len(row)) if row[t]==c}
         for n,row in rows.items() for c in range(83)}
forbid = {key:{j for i in ts for j in (i-1,i+1)} for key,ts in sites.items()}


def build(seed):
    rng = Random(seed)
    decks = {n:d.copy() for n,d in pins.items()}
    active = [set() for _ in range(83)]
    for n,d in decks.items():
        for c,h in d.items():
            assert not active[h] & forbid[n,c]
            active[h].update(sites[n,c])
    order = list(rows)
    rng.shuffle(order)
    for n in order:
        cs = sorted(set(range(83))-decks[n].keys())
        hs = sorted(set(range(83))-set(decks[n].values()))
        rng.shuffle(hs)
        costs = np.array([[int(bool(forbid[n,c]&active[h])) for h in hs] for c in cs])
        ii,jj = linear_sum_assignment(costs)
        if costs[ii,jj].sum():
            return None
        for i,j in zip(ii,jj):
            c,h = cs[i],hs[j]
            decks[n][c] = h
            active[h].update(sites[n,c])
    pals = [{h for h,ts in enumerate(active) if t in ts} for t in range(max(map(len,rows.values())))]
    for t in range(1,len(pals)):
        available = sorted(set(range(83))-set.union(*pals[t-1:t+2]))
        pals[t].update(available[:26-len(pals[t])])
    pals = list(map(sorted,pals))
    inputs = {}
    for n,row in rows.items():
        d = [decks[n][c] for c in range(83)]
        assert sorted(d)==list(range(83))
        inputs[n] = [None]
        for t in range(1,len(row)):
            assert len(pals[t])==26 and not set(pals[t])&set(pals[t-1])
            i = pals[t].index(d[row[t]])
            assert d.index(pals[t][i])==row[t]
            inputs[n].append(i)
    for names,k in groups:
        assert len({tuple(inputs[n][1:k+1]) for n in names})==1
    return dict(palettes=pals,decks={n:[d[c] for c in range(83)] for n,d in decks.items()}), inputs


if __name__=="__main__":
    for seed in range(1987000,1987100):
        result = build(seed)
        if result:
            break
    assert result
    key,inputs = result
    calls = {}
    for names,k in groups:
        for n,m in combinations(names,2):
            fixed = pins[n].keys()
            same,different = [],[]
            for t in range(k+1,min(len(rows[n]),len(rows[m]))):
                a,b = rows[n][t],rows[m][t]
                if a in fixed or b in fixed:
                    expected = a==b
                    assert expected==(inputs[n][t]==inputs[m][t])
                    (same if expected else different).append(t)
            calls[n+"/"+m] = dict(same=same,different=different)
            print(n,m,len(same),len(different), "early", [i for i in different if i<50], [i for i in same if i<50])
    out = dict(coordinates="Zero-based raw. Group openings raw[1,25) and raw[1,21); previously exposed full bodies; within-group predictions use only the corresponding opening ties and observed later ciphertext.",seed=seed,calls=calls,key=key,key_hash=sha256(json.dumps(key,sort_keys=True).encode()).hexdigest(),hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
