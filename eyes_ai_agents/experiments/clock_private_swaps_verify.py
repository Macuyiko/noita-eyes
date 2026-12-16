"""Verify the period-102 full witness and a counting lower bound without a solver."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here=Path(__file__).parent
source=here.parent/'data/corpus.json'
artifact=here/'clock_private_swaps_period.json'
report=json.loads(artifact.read_bytes())
raw=json.loads(source.read_bytes())['full']
rows=[r[1:] for r in raw.values()]
entry=report['results']['102']
perms=entry['permutations']
pairs=[]
for p in perms:
    trans=[(a,b) for a,b in enumerate(p) if a<b and p[b]==a]
    restored=list(range(83))
    for a,b in trans:restored[a],restored[b]=restored[b],restored[a]
    assert restored==p and len(trans)<=4
    pairs.append(trans)
for width,schedule in entry['palettes'].items():
    assert len(schedule)==102
    for t,read in enumerate(schedule):
        assert len(set(read))==int(width) and not set(read)&set(schedule[t-1])
    for r,p in zip(rows,perms):
        for t,ct in enumerate(r):
            # Derive a plaintext and encrypt it again independently of the search.
            outputs=[p.index(slot) for slot in schedule[t%102]]
            pt=outputs.index(ct)
            assert outputs[pt]==ct
for p in range(1,102):
    n,i,j,c=report['rejected'][str(p)]
    assert raw[n][i]==raw[n][j]==c and 1<=i<j
    assert (j-i-1)%p==0 or (j-i+1)%p==0
subset=[0,2,3,4,5,7,8]
costs={}
for c in range(83):
    edges=set()
    for a,b in combinations(range(len(subset)),2):
        x,y=rows[subset[a]],rows[subset[b]]
        if any(v==c and any(0<=j<len(y) and y[j]==c for j in (t-1,t+1)) for t,v in enumerate(x)):
            edges.add((a,b))
    if edges:
        costs[c]=min(mask.bit_count() for mask in range(1<<len(subset))
                     if all(mask & ((1<<a)|(1<<b)) for a,b in edges))
assert sum(costs.values())==43>6*len(subset)
print(sum(map(len,rows)),sum(costs.values()),list(entry['palettes']))
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(subset=[list(raw)[i] for i in subset],
    costs=costs,swaps=pairs,period=102,cells=sum(map(len,rows)),widths=list(entry['palettes']),
    coordinates='Zero-based raw[1,end), verification of period minimality and swap bound. No holdout.',
    hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,artifact,Path(__file__))}),indent=1))
