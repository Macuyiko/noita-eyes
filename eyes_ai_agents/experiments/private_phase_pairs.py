"""Free starting phases for a shared periodic additive wheel."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from private_period_clock import edges,analyze,P,INV,reduce_rows

HERE=Path(__file__).resolve().parent

def shifted(links,phases):
    # Using absolute clock time t+phase adds one panel-specific constant
    # to its card coordinates; free private deck orders absorb it.
    return [(u,t+phases.get(u[0],0),v,s+phases.get(v[0],0)) for u,t,v,s in links]

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'private_unit_clock.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    windows=json.loads(prior.read_bytes())['registered']
    groups=[('east',('W4','E5'),(4,5)),('west',('W1','E2'),(0,2,6))]
    results={}
    rng=random.Random(1676)
    plants=[]
    for name,pair,selection in groups:
        sub={p:data[p] for p in pair}
        links=edges(sub,[windows[i] for i in selection])
        records={}
        for period in range(1,36):
            live=[]
            for offset in range(period):
                shifted_links=shifted(links,{pair[1]:offset})
                basis,_,collision=analyze(shifted_links,period)
                if collision is None:
                    live.append(dict(offset=offset,dimension=basis.shape[1]))
                if offset==0:
                    assert shifted_links==links
            records[period]=live
        results[name]=records
        # Plant with exactly the same aligned times and independent slots.
        d=5
        ph={pair[0]:0,pair[1]:2}
        steps=[rng.randrange(P) for _ in range(d)]
        phase=[0]
        for t in range(150):phase.append((phase[-1]+steps[t%d])%P)
        parent={}
        def root(x):
            parent.setdefault(x,x)
            if parent[x]!=x:parent[x]=root(parent[x])
            return parent[x]
        for (p,c),t,(q,f),s in links:parent[root((p,t))]=root((q,s))
        heads={root(u):rng.randrange(37) for u in list(parent)}
        decks={p:rng.sample(range(P),P) for p in pair}
        def emit(p,t):return decks[p][(heads[root((p,t))]+phase[t+ph[p]])%P]
        plant=[((p,emit(p,t)),t,(q,emit(q,s)),s) for (p,c),t,(q,f),s in links]
        basis,_,collision=analyze(shifted(plant,ph),d)
        assert collision is None and len(reduce_rows(np.vstack((basis.T,steps)),INV,P))==basis.shape[1]
        plants.append([decks,steps,ph,sorted(heads.items())])
        print(name,[(k,len(v)) for k,v in records.items() if v],flush=True)
    out=dict(records=results,groups=groups,scope='Raw header-inclusive named windows; within each pair maximal literal body opening; independent decks and phases; no bounds on head count. Preexposed, linear necessary test only.',
             plant_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'private_period_clock.py',HERE/'stutter_common_slope.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
