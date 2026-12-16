"""Check asynchronous equal-head reads followed by simultaneous card returns.

If T is the shared slot move after the first read and P is the product
from the second read up to the simultaneous return, the two later heads
are P(T(h)) and P(h). Commutation makes these T-neighbors; a universal
no-doubles guard forbids both being readable. Private decks are allowed.
"""
import hashlib
import json
from pathlib import Path

here=Path(__file__).parent
source=here.parent/'data/corpus.json'
raw=json.loads(source.read_bytes())['full']
hypotheses=here/'clock_packet_joint.json'
edges=json.loads(hypotheses.read_bytes())['results']['weak']['edges']
certificates=[]
for n,i,m,j in edges:
    if j!=i+1:continue
    c,d=raw[n][i],raw[m][j]
    for k in range(j+1,min(len(raw[n]),len(raw[m]))):
        if raw[n][k]==c and raw[m][k]==d:
            certificates.append(dict(first=[n,i,c],second=[m,j,d],return_raw=k))
assert len(certificates)==2
# Boundary construction for the implicated reads only: common one-switch
# clock, both equalities, both simultaneous returns, 37 guarded heads.
A=list(range(83));B=list(range(83))
A[0],A[4]=4,0
A[3],A[1]=1,3
for x in range(7):B[x]=(x+1)%7
H={0,3}
for x in range(7,77,2):
    H.add(x)
    A[x]=B[x]=x+1
    A[x+1]=B[x+1]=x
for move in (A,B):
    assert sorted(move)==list(range(83)) and H.isdisjoint(move[h] for h in H)
assert len(H)==37
positions={73:(0,4)}
for t in range(73,109):
    move=A if t<78 else B
    positions[t+1]=tuple(move[x] for x in positions[t])
assert positions[73][0]==positions[74][1]==positions[77][0]==positions[78][1] in H
assert set(positions[109])<=H
print(certificates,positions[109])
paths=(source,hypotheses,Path(__file__))
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(certificates=certificates,
    local_noncommuting=dict(A=A,B=B,H=sorted(H),positions=positions,switch_raw=78),
    coordinates='Zero-based raw indices in previously exposed data. One hypothesized equal input at a time; six individual reads in local boundary construction, no full-key claim.',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
