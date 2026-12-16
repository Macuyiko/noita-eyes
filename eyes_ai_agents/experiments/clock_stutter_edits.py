"""Exact minimum plaintext edits in two stutters conditional on copied openings."""
from clock_opening_transfer import (np, linear_sum_assignment, rows, pins, sites,
                                   forbid, build, anchor_count, here, source)
from pathlib import Path
from hashlib import sha256
import json

next_id = anchor_count
cases = {}
for n,m,start,end in [("E1","W1",25,50),("E4","E5",25,43)]:
    weights = np.zeros((83,83),dtype=int)
    for t in range(start,end):
        weights[rows[n][t],rows[m][t]] += 1
    cost = -weights.copy()
    for x in range(83):
        for y in range(83):
            if (pins[n].get(x)!=pins[m].get(y) or sites[n,x]&forbid[m,y]):
                cost[x,y] = 10000
    ii,jj = linear_sum_assignment(cost)
    assert (cost[ii,jj]<=0).all()
    bound = end-start+int(cost[ii,jj].sum())
    for x,y in zip(ii.tolist(),jj.tolist()):
        if weights[x,y] and x not in pins[n]:
            pins[n][x] = pins[m][y] = next_id
            next_id += 1
    cases[n+"/"+m] = dict(start=start,end=end,lower=bound)
for seed in range(1987000,1987100):
    result = build(seed)
    if result:
        break
assert result
key,inputs = result
for pair,case in cases.items():
    n,m = pair.split("/")
    edits = [t for t in range(case["start"],case["end"]) if inputs[n][t]!=inputs[m][t]]
    assert len(edits)==case["lower"]
    case["witness_edits"]=edits
print(cases)
paths = [source,here/"clock_opening_transfer.py",Path(__file__)]
out=dict(cases=cases,key=key,seed=seed,coordinates="Zero-based raw, half-open. Previously exposed full nine body panels; shared arbitrary clock, fixed injective heads, private initial decks, universal no doubles. Both opening-copy assumptions.",key_hash=sha256(json.dumps(key,sort_keys=True).encode()).hexdigest(),hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
