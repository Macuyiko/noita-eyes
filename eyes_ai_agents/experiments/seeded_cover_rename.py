"""Repeat the E1 prefix scan with preserved repetition structure and permuted labels."""
import hashlib
import json
from pathlib import Path
import random
import numpy as np
from seeded_cover_cuts import ROOT, assignments, positions, prefix, table


if __name__=='__main__':
    path=Path(__file__).with_name('seeded_cover_cuts.json')
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_text())['full']
    rename=random.Random(1391).sample(range(83),83)
    row=[rename[c] for c in rows['E1']]
    best=[0,0]
    for seed,r in json.loads(path.read_text())['results'].items():
        perms=table(int(seed),83,12)
        starts=positions([list(range(83)),*perms[3:]])
        rules=np.array(perms[:3],dtype=np.uint8)
        for s in r['covers']:
            for bits in assignments(perms[:3],set(s)):
                cls=np.array(bits,dtype=np.int8)
                for reset in (0,1):
                    best[reset]=max(best[reset],prefix(row[reset:],starts,rules,cls))
    print(best)
    files=[path,corpus,Path(__file__),path.with_suffix('.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(best=best,rename=rename,
            hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
