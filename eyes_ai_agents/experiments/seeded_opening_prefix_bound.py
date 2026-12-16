import hashlib
import json
from pathlib import Path
import numpy as np
from seeded_three_class_stride import START,setup,geometry

HERE=Path(__file__).resolve().parent


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    rows=list(data.values());counts=[];total=len({r[0] for r in rows})
    for t in range(1,min(map(len,rows))):
        total+=len({tuple(r[1:t+1]) for r in rows})
        counts.append(total)
    last=sum(v<=60 for v in counts);assert last==14
    keys=[]
    for seed in range(START,START+64):
        moves,roots=geometry(setup(seed),0)
        header={roots[0].tolist().index(r[0]) for r in rows}
        assigned={h:0 for h in header}
        slots=np.argsort(roots,axis=1)
        for t in range(last+1):
            for i,row in enumerate(rows):
                h=int(slots[i,row[t]])
                if h not in assigned:
                    assigned[h]=next(k for k,cap in enumerate((25,25,10)) if list(assigned.values()).count(k)<cap)
                slots[i]=moves[assigned[h],slots[i]]
        assert len(assigned)<=counts[last-1]
        for k,cap in enumerate((25,25,10)):
            while list(assigned.values()).count(k)<cap:
                assigned[next(h for h in range(83) if h not in assigned)]=k
        for row in rows:
            deck=roots[0].copy()
            for c in row[:last+1]:
                h=deck.tolist().index(c);deck=deck[np.argsort(moves[assigned[h]])]
        keys.append(hashlib.sha256(bytes([assigned.get(h,3) for h in range(83)]+roots[0].tolist()+moves.flatten().tolist())).hexdigest())
    files=[Path(__file__),source,HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(prefix_bounds=counts,keys=keys,coordinates='raw0 header plus t body cells across all nine exposed panels',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':main()
