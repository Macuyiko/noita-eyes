"""Common opening under a time-only clock with unrestricted private decks."""
from hashlib import sha256
from pathlib import Path
from itertools import combinations
import json
from random import Random

import numpy as np
from scipy.optimize import linear_sum_assignment

here = Path(__file__).parent
source = here.parent / "data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
names = list(rows)
sites = {(n,c):{t for t in range(1,len(row)) if row[t]==c}
         for n,row in rows.items() for c in range(83)}
forbid = {k:{u for t in ts for u in (t-1,t+1)} for k,ts in sites.items()}
conflicts = []
for t in (1,2):
    for n,m in combinations(names,2):
        a,b = rows[n][t],rows[m][t]
        for i in sorted(sites[n,a]):
            for j in (i-1,i+1):
                if j in sites[m,b]:
                    conflicts.append([t,n,m,i,j])
assert len(conflicts)==2


def fit(seed):
    rng = Random(seed)
    decks = {n:{66:66,5:5} if n!="W4" else {66:81,5:82} for n in names}
    occupied = [set() for _ in range(83)]
    for n in names:
        for c,h in decks[n].items():
            if forbid[n,c] & occupied[h]:
                return None
            occupied[h].update(sites[n,c])
    order = names.copy()
    rng.shuffle(order)
    for n in order:
        cs = sorted(set(range(83))-decks[n].keys())
        hs = sorted(set(range(83))-set(decks[n].values()))
        rng.shuffle(hs)
        costs = np.array([[int(bool(forbid[n,c] & occupied[h])) for h in hs] for c in cs])
        ii,jj = linear_sum_assignment(costs)
        if costs[ii,jj].sum():
            return None
        for i,j in zip(ii,jj):
            c,h = cs[i],hs[j]
            decks[n][c] = h
            occupied[h].update(sites[n,c])
    palettes = [{h for h,times in enumerate(occupied) if t in times}
                for t in range(max(map(len,rows.values())))]
    for t in range(1,len(palettes)):
        excluded = set.union(*palettes[max(0,t-1):t+2])
        palettes[t].update(sorted(set(range(83))-excluded)[:26-len(palettes[t])])
    palettes = [sorted(v) for v in palettes]
    for t in range(1,len(palettes)):
        assert len(palettes[t])==26 and set(palettes[t]).isdisjoint(palettes[t-1])
    words = {}
    for n,row in rows.items():
        inverse = {v:k for k,v in decks[n].items()}
        assert len(inverse)==83
        tape = [palettes[t].index(decks[n][row[t]]) for t in range(1,len(row))]
        assert [inverse[palettes[t][p]] for t,p in enumerate(tape,1)]==row[1:]
        words[n] = tape[:2]
    assert len({tuple(words[n]) for n in names if n!="W4"})==1
    assert all(x!=y for x,y in zip(words["W4"],words["E1"]))
    return dict(decks={n:[v[c] for c in range(83)] for n,v in decks.items()},
                palettes=palettes,opening=words)


for seed in range(1986000,1986100):
    witness = fit(seed)
    if witness:
        break
assert witness
print(conflicts,witness["opening"],seed)
out = dict(conflicts=conflicts,seed=seed,witness=witness,
           coordinates="Zero-based raw. All raw[1,end) fitted on all nine panels, no holdout. One common arbitrary ordered 26-head palette per tick. Ciphertext labels are private permutations of root labels.",
           key_hash=sha256(json.dumps(witness,sort_keys=True).encode()).hexdigest(),
           hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
