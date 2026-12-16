"""Best literal persistence after distinct class headers under iid third-class inputs."""
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path
import hashlib
import json
import math
import numpy as np
from reserve_phrase import layouts, relations, solve, ROOT


def agreement(k,r,length):
    best=0
    key=None
    for holes,cycle,_ in layouts(k,r):
        cycle=np.array(cycle)
        allowed=np.array([np.roll(cycle,-t)<3*k for t in range(length)],dtype=np.int16)
        base=allowed[:,cycle<3*k].sum(axis=1)
        reserve=allowed[:,cycle>=3*k]
        patterns=np.array(list(combinations(range(r),r-k)))
        choices=base+reserve[:,patterns].sum(axis=2).T
        for i,counts in enumerate(choices.tolist()):
            score=math.prod(counts)
            if score>best:
                best=score
                key=dict(holes=holes,agreeing_reserve=cycle[cycle>=3*k][patterns[i]].tolist(),
                         counts=choices[i].tolist())
    return best,key


def checks():
    k,r=2,3
    _,cycle,chart=next(layouts(k,r))
    for pt in product('ab',repeat=4):
        for ct in product(range(3),repeat=4):
            letters=sorted(set(pt))
            ok=False
            for hs in permutations([i for i in range(5) if chart>>i&1],len(letters)):
                mapping=dict(zip(letters,hs))
                positions=[(mapping[a]-t)%5 for t,a in enumerate(pt)]
                if (len(set(zip(ct,positions)))==len(set(ct))==len(set(positions)) and
                    sum(not(chart>>v&1) for v in set(positions))<=1):
                    ok=True
            parts=relations(pt,ct,5)
            assert ok==(parts is not None and solve(parts,chart,2,3) is not None)
    best=0
    for spare in [i for i in range(5) if not chart>>i&1]:
        shared={spare}|{i for i in range(5) if chart>>i&1}
        legal=[i for i in range(5) if chart>>i&1]
        best=max(best,sum(all((h-t)%5 in shared for t,h in enumerate(w))
                          for w in product(legal,repeat=5)))
    assert agreement(k,r,5)[0]==best


if __name__=='__main__':
    checks()
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_text())['full']
    length=next(i for i,(a,b) in enumerate(zip(rows['E1'][1:],rows['W1'][1:])) if a!=b)
    best,key=agreement(20,23,length)
    p=Fraction(best,20**length)
    print(length,float(p),key)
    files=[corpus,Path(__file__),Path(__file__).with_name('reserve_phrase.py'),Path(__file__).with_name('rotating_reserve_opening.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(length=length,favorable=best,total=20**length,
        probability=float(p),example=key,coordinates='raw header is input, literal E1/W1[1:25), no PT letter assignment assumed',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
