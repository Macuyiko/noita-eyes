"""Inventory certificate when the nine distinct headers are encrypted normally."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from marker_first_use import ROOT,build,assign,inventories,initial


def profile(data):
    framed={p:[-1]+v for p,v in data.items()}
    v=inventories(framed)
    return v,{p:len(v[s[0]]) for p,s in data.items()}


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    rows,cls=build(83,[20]*3)
    rows=np.array(rows)
    v,bounds=profile(data)
    e=[x for x in v if len(v[x])>=20]
    q={p:[-1]+s for p,s in data.items()}
    pairs=[(x,y) for x,y in itertools.combinations(e,2) if assign(initial(q,v,x,y,rows),np.arange(83))[0]]
    # Generate cases in which a header really is a marker. Check both
    # calculated inventories contain every actual initial resident label.
    rng=np.random.default_rng(1408)
    for z in range(25):
        deck=rng.permutation(83)
        markers=rng.choice(20,2)+[20,40]
        panels={}
        for j,(p,s) in enumerate(data.items()):
            cur=deck.copy()
            seq=[]
            for t in range(len(s)):
                h=markers[j] if t==0 and j<2 else rng.choice([*range(20),*markers])
                seq.append(int(cur[h]))
                cur=cur[np.argsort(rows[h//20])]
            panels[p]=seq
        sets,_=profile(panels)
        for bank,h in enumerate(markers,1):
            assert set(deck[20*bank:20*(bank+1)])<=sets[int(deck[h])]
    out=dict(header_bounds=bounds,header_values={p:s[0] for p,s in data.items()},
             initial_marker_candidates={x:sorted(v[x]) for x in e},pairs=pairs,plants=25,
             coords='common raw0 reset; all nine full panels; retrospective; prefix before first marker occurrence',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,Path(__file__),Path(__file__).with_name('marker_first_use.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(bounds,pairs)
