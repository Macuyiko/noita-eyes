import hashlib,json,random
from pathlib import Path
from unittest.mock import patch
from pysat.solvers import Solver as Sat
import guard_path_back as back
import unknown_guard_arc as arc
rng=random.Random(146701)
fixture=back.here/"guard_path_prefix_1_25.json"
k=json.loads(fixture.read_bytes())["result"]
heads=set(k["heads"]);trigger=set(k["trigger"]);deck=rng.sample(range(83),83)
panels={};raws={}
for name,row in arc.rows.items():
    text=rng.choices(sorted(heads),k=len(row)-1)
    if name in ("W1","E2"):
        for l,r in [(0,24),(28,32),(36,49)]:text[l:r]=raws["E1"][l:r]
    raws[name]=text;state=deck.copy();encoded=[row[0]]
    for s in text:
        encoded.append(state[s])
        if s in trigger:state[0],state[2]=state[2],state[0]
        state=state[1:]+state[:1]
    panels[name]=encoded
def make_known(*args):
    cls,h,r=arc.make(*args)
    flags_start=max(abs(v) for c in cls for v in c)+2
    cls.extend([[p if i in heads else -p] for i,p in enumerate(h)])
    cls.extend([[r[x][deck.index(x)]] for x in range(83)])
    cls.extend([[flags_start+i if i in trigger else -(flags_start+i)] for i in range(83)])
    return cls,h,r
with patch.object(back,"rows",panels),patch.object(arc,"rows",panels):
    with patch.object(back,"make",make_known):known=back.solve(1,137,30000)
    assert known["status"] and all(n==len(r)-1 for n,r in zip(known["fits"],panels.values()))
    hidden=back.solve(1,137,30000)
print(known["status"],hidden["status"],flush=True)
(back.here/"guard_path_plant.json").write_text(json.dumps(dict(known=known,hidden=hidden,key_hash=hashlib.sha256(bytes(deck+sorted(heads)+sorted(trigger))).hexdigest(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (fixture,back.src,Path(__file__),Path(back.__file__),Path(arc.__file__))})))
