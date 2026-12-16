"""Canonical action tables under permutations preserving the root triple."""
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
TABLES={}


def signature(p):
    unseen=set(range(len(p))); necklaces=[]
    while unseen:
        start=min(unseen); cycle=[]; x=start
        while x not in cycle: cycle.append(x); x=p[x]
        assert x==start; unseen.difference_update(cycle)
        marks=tuple(int(c<3) for c in cycle)
        necklaces.append(min(marks[j:]+marks[:j] for j in range(len(marks))))
    return tuple(sorted(necklaces))


def representatives(n):
    if n not in TABLES:
        classes={}
        for p in itertools.permutations(range(n)):
            key=signature(p)
            if key not in classes: classes[key]=p
        TABLES[n]=tuple(sorted(classes.values()))
    return TABLES[n]


def conjugate(p,h):
    out=[None]*len(p)
    for c in range(len(p)): out[h[c]]=h[p[c]]
    return tuple(out)


def canonicalize(values,action):
    """Known-chart oracle only. Never called by unknown-key fitting."""
    n=len(action); wanted=signature(action)
    target=next(p for p in representatives(n) if signature(p)==wanted)
    for front in itertools.permutations(range(3)):
        for tail in itertools.permutations(range(3,n)):
            h=front+tail
            if conjugate(action,h)==target:
                transformed=[sum(1<<h[c] for c in range(n) if mask>>c&1) for mask in values]
                assert transformed[0]==7
                return transformed,{c:h[c] for c in range(n)}
    raise AssertionError('canonical action not in root-preserving orbit')


def save():
    out={str(n):representatives(n) for n in (5,9)}
    (HERE/'canonical_tables.json').write_text(json.dumps(out,indent=2)+'\n')
    return {n:len(representatives(n)) for n in (5,9)}


if __name__=='__main__': print(save())
