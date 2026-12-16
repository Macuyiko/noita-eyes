"""Run the 37-index pruning on a feasible nine-panel sparse-alphabet control."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from paperclip_absolute37 import compile_blocks
from paperclip_sparse37 import CORPUS, lookup, search, ties


def main():
    data=json.loads(CORPUS.read_bytes())['full']
    rng=random.Random(2067)
    ring=rng.sample(range(83),83)
    ranks={x:i for i,x in enumerate(ring)}
    heads=rng.sample(range(82),37)
    s=13
    inputs={k:rng.choices(heads,k=len(seq)-1) for k,seq in data.items()}
    # Shared 60-cell opening supplies 60 genuine ties, one per position.
    inputs['W1'][:60]=inputs['E1'][:60]
    plant={}
    for k,hs in inputs.items():
        raw=[17 if k in ('E1','W1') else rng.randrange(83)]
        for t,h in enumerate(hs):
            o=t*s%83
            visible=ring[o:]+ring[:o]
            visible.remove(raw[-1])
            raw.append(visible[h])
        plant[k]=raw
    edges={'control':[(('E1',i),('W1',i)) for i in range(1,61)]}
    assert set.union(*(set(v) for v in inputs.values()))==set(heads)
    blocks=compile_blocks(plant,s,edges)
    selected=[]
    known=sum(1<<j for j in heads)
    for labels,rows in blocks:
        occ=sum(1<<ranks[x] for x in labels)
        keep=[row for row in rows if int(row[0])+(int(row[1])<<64)==occ and
              not (int(row[4])+(int(row[5])<<64))&~known]
        assert keep
        selected.append(np.array(keep,dtype=np.uint64))
    nodes=np.zeros(len(selected),np.int64)
    assert search(selected,0,*([np.uint64(0)]*6),lookup(),37,nodes,100000)==1
    report=Path(__file__).with_name('paperclip_absolute37.json')
    result=json.loads(report.read_bytes())
    for rate,r in result['results'].items():
        assert r['status']==0
        print(rate,[(len(g),v) for g,v in zip(r['labels'],r['nodes']) if v])
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2067,rate=s,heads=heads,ring=ring,cells=sum(map(len,inputs.values())),equalities=60,known_branch_accepted=True,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p,CORPUS,report)}),indent=1))

if __name__=='__main__':main()
