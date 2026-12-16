"""Refit private decks at the first viable tail/period lengths, preserving group openings."""
from clock_table_reuse import raw,source,full_clock
from clock_opening_transfer import pins
from pathlib import Path
from hashlib import sha256
from random import Random
import json
import numpy as np
from scipy.optimize import linear_sum_assignment


def attempt(n,tail,opening_pins=pins):
    succ=list(range(1,n))+[tail]
    neighbors=[(1<<j)|sum(1<<k for k in range(n) if succ[k]==i and k!=j) for i,j in enumerate(succ)]
    need={p:[0]*83 for p in raw}
    forbidden={p:[0]*83 for p in raw}
    for p,r in raw.items():
        state=0
        for c in r[1:]:
            need[p][c]|=1<<state
            forbidden[p][c]|=neighbors[state]
            state=succ[state]
    if any(v&w for p in raw for v,w in zip(need[p],forbidden[p])):
        return "within",None
    initial=[0]*83
    for p,assign in opening_pins.items():
        for c,h in assign.items():
            if initial[h]&forbidden[p][c]:return "tie",None
            initial[h]|=need[p][c]
    for seed in range(16):
        rng=Random(1992000+seed)
        occupied=initial.copy()
        decks={p:dict(d) for p,d in opening_pins.items()}
        panels=list(raw)
        rng.shuffle(panels)
        for p in panels:
            cs=sorted(set(range(83))-decks[p].keys())
            hs=sorted(set(range(83))-set(decks[p].values()))
            rng.shuffle(hs)
            cost=np.array([[bool(occupied[h]&forbidden[p][c]) for h in hs] for c in cs],dtype=int)
            ii,jj=linear_sum_assignment(cost)
            if cost[ii,jj].sum():break
            for i,j in zip(ii,jj):
                c,h=cs[i],hs[j]
                decks[p][c]=h
                occupied[h]|=need[p][c]
        else:
            required=[{h for h,b in enumerate(occupied) if b>>i&1} for i in range(n)]
            if max(map(len,required))>26:continue
            tables=full_clock(required,succ)
            if any(len(tab)!=26 for tab in tables):continue
            assert all(set(tab).isdisjoint(tables[succ[i]]) for i,tab in enumerate(tables))
            words={}
            for p,r in raw.items():
                inverse={y:x for x,y in decks[p].items()}
                assert len(inverse)==83
                state=0
                words[p]=[]
                for c in r[1:]:
                    words[p].append([inverse[h] for h in tables[state]].index(c))
                    state=succ[state]
            for group,k in [(("E1","W1","E2"),24),(("E4","W4","E5"),20)]:
                if opening_pins[group[0]]:
                    assert len({tuple(words[p][:k]) for p in group})==1
            return "fit",dict(seed=seed,states=n,tail=tail,period=n-tail,tables=tables,decks={p:[d[c] for c in range(83)] for p,d in decks.items()})
    return "search cap",None


if __name__=="__main__":
    statuses={}
    for n in range(95,119):
        for tail in range(n):
            status,key=attempt(n,tail)
            statuses[status]=statuses.get(status,0)+1
            if key:break
        if key:break
    print(statuses, (key["states"],key["tail"]) if key else None)
    relaxed_status,relaxed=attempt(95,51,{p:{} for p in raw})
    print("relaxed",relaxed_status)
    paths=[source,Path(__file__),Path(__file__).with_name("clock_table_reuse.py"),Path(__file__).with_name("clock_opening_transfer.py")]
    out=dict(statuses=statuses,relaxed=relaxed,relaxed_status=relaxed_status,key=key,key_hash=sha256(json.dumps(key,sort_keys=True).encode()).hexdigest(),coordinates="Full raw[1,end), previously exposed; arbitrary private decks, two copied opening groups. Enumerate state count then tail. Earlier lower bound 95 derived independently from within-panel returns.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
