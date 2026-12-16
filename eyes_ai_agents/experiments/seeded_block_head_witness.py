import hashlib
import json
from pathlib import Path
import random

import numpy as np
from seeded_block_returns import derive, pack, rows_for

HERE=Path(__file__).resolve().parent


def main():
    source=HERE.parent/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    flat,ends=pack(rows);prior=HERE/'seeded_block_returns.json'
    witnesses=[];missed=[]
    for seed,offset,forced in json.loads(prior.read_bytes())['passed']:
        root,base=rows_for(seed);slots=np.argsort(root);base=np.array(base)
        block={(offset+j)%83 for j in range(16)}
        edges=[(h,int(base[h])) for h in range(83) if h not in block]
        rng=random.Random(seed*83+offset)
        for attempt in range(4):
            heads={h for h in range(83) if forced[h]==1}
            for h in rng.sample(range(83),83):
                if forced[h]!=0:continue
                heads.add(h)
                if any(a in heads and b in heads for a,b in edges):heads.remove(h)
            if heads&block and all(base[b] in heads for b in block):continue
            tags=np.full(83,-1,np.int8);tags[list(heads)]=1
            if derive(slots,base,offset,flat,ends,tags):
                witnesses.append([seed,offset,sorted(heads)])
                break
        else:missed.append([seed,offset])
    sizes=[len(r[2]) for r in witnesses]
    audit=random.Random(1652).sample(witnesses,8)
    for seed,offset,head_list in audit:
        root,base=rows_for(seed)
        block={(offset+j)%83 for j in range(16)}
        exits={base[h] for h in block}
        heads=set(head_list)
        for row in rows:
            for card in set(row):
                active={root.index(card)}
                for symbol in row:
                    if symbol==card:active &= heads
                    reachable={base[h] for h in active-block}
                    if active&block:reachable |= exits
                    active=reachable-heads if symbol==card else reachable
                    assert active
    paths=[source,prior,Path(__file__),HERE/'seeded_block_returns.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(witnesses=witnesses,unresolved=missed,forward_audit=[[s,o] for s,o,_ in audit],
        coordinates='all nine raw0 full previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))
    print(len(sizes),len(missed),min(sizes,default=None),max(sizes,default=None))


if __name__=='__main__':
    main()
