"""Independent weighted-cover certificate from within-panel equal-card gaps alone."""
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
ALL=(1<<83)-1


def eye_masks(rows):
    by_eye=[set() for _ in range(83)]
    for p in rows:
        positions={}
        for i,c in enumerate(p[1:],1):
            by_eye[c].update(i-j for j in positions.setdefault(c,[]))
            positions[c].append(i)
    masks={}
    for length in range(2,84):
        legal=sum(1<<c for c,gaps in enumerate(by_eye)
                  if not any((g-1)%length==0 or (g+1)%length==0 for g in gaps))
        if legal.bit_count()>=length:
            masks[length]=legal
    return masks


def cover(masks,budget):
    options=[[k for k,m in masks.items() if m>>c&1] for c in range(83)]
    def walk(mask,left):
        if mask==ALL:return []
        candidates=min(([k for k in options[c] if k<=left] for c in range(83) if not mask>>c&1),key=len)
        for k in candidates:
            rest=walk(mask|masks[k],left-k)
            if rest is not None:return [k,*rest]
        return None
    return walk(0,budget)


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    rows=obj['full']
    masks=eye_masks(rows.values())
    cost=83
    while cover(masks,cost) is None:cost+=1
    # Second enumeration: all distinct length sets of cost <=83, in increasing
    # order; no branching on a difficult label or use of the packing routine.
    reached=0
    visited=0
    def audit(lo,left,mask):
        nonlocal reached,visited
        visited+=1
        if mask==ALL:reached+=1
        for k,m in masks.items():
            if lo<=k<=left:audit(k+1,left-k,mask|m)
    audit(2,83,0)
    assert reached==0 and cost>83
    minimum_sets=[]
    for n in range(1,10):
        for names in itertools.combinations(rows,n):
            if cover(eye_masks([rows[name] for name in names]),83) is None:
                minimum_sets.append(names)
        if minimum_sets:break
    rng=random.Random(1852)
    plants=[]
    for lengths in [[83],[29,41,13],[37,46],[9,17,26,31]]:
        root=rng.sample(range(83),83)
        legs=[]
        cursor=0
        for length in lengths:
            cycle=root[cursor:cursor+length]
            cursor+=length
            legs.extend((cycle,h) for h in range(0,length-1,2))
        sample=[]
        for row in rows.values():
            phase=rng.randrange(83)
            sample.append([cycle[(h+t+phase)%len(cycle)] for t,(cycle,h) in
                           enumerate(rng.choices(legs,k=len(row)))])
        pm=eye_masks(sample)
        assert all(k in pm for k in lengths) and cover(pm,83) is not None
        plants.append(dict(lengths=lengths,hash=hashlib.sha256(bytes(root)).hexdigest()))
    return dict(min_cost=cost,cover_at_min=cover(masks,cost),subsets_visited=visited,feasible_at_83=reached,
                smallest_panel_sets=minimum_sets,plants=plants,seed=1852,coords=obj['coordinates'],
                eligible={k:[i for i in range(83) if m>>i&1] for k,m in masks.items()},
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,Path(__file__)]})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
