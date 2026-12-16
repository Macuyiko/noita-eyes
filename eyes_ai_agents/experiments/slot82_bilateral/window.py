from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from run import here,root,source,search,advance,physical,CAP

first = here/"result.json"
full = json.loads(first.read_bytes())["results"]["actual"]
row = json.loads(source.read_bytes())["full"]["W1"][1:]
cut = full["cut"]
order = full["order"][:full["depth"]]
low,high = min(order),max(order)+1
assert len(order)==89 and set(order)==set(range(low,high))
parents = []
previous = [0,0]
backward = [i<cut for i in order]
for j,side in enumerate(backward,1):
    parents.append(previous[side])
    previous[side]=j
st,nodes,depth,trace,labels = search(np.array([row[i] for i in order]),
    np.array(backward),np.array(parents),CAP)
assert st==1 and depth==len(order)
reads = dict(zip(order,trace.tolist()))
unused = iter(sorted(set(range(83))-set(labels.tolist())))
key = [next(unused) if x==-1 else int(x) for x in labels]
for t in range(cut-1,low-1,-1):
    key = [key[i] for i in advance[reads[t]]]
active = set(trace.tolist())
assert physical(row[low:high],key,active)==[reads[i] for i in range(low,high)]
right = len(physical(row[low:],key,active))-len(order)
left = 0
deck = key.copy()
for eye in reversed(row[:low]):
    site = (deck.index(eye)-2)%83
    if site not in active:
        break
    deck = [deck[i] for i in advance[site]]
    left+=1
paths = (source,first,here/"run.py",here/"WINDOW_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
out = dict(raw_window=[low+1,high+1],active=sorted(active),key=key,
           reads=[reads[i] for i in range(low,high)],nodes=nodes,
           left_flank=left,right_flank=right,hashes=hashes)
(here/"window.json").write_text(json.dumps(out,indent=2)+"\n")
print(out["raw_window"],len(active),left,right,nodes)
