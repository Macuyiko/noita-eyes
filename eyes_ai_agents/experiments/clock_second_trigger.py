"""Necessary two-panel constraints for a common 83-cycle with at most one marker per body prefix."""
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent


def trace(row, mark):
    ordinary = {}
    pinned = {}
    for i,c in enumerate(row):
        phase = i + (mark >= 0 and i > mark)
        if i == mark:
            pinned[c] = phase
        else:
            ordinary.setdefault(c,set()).add(phase)
    return pinned,ordinary


def compatible(a,b):
    # A shared label has one slot. Two ordinary reads one phase apart would
    # require adjacent normal heads. A marked read pins the slot precisely.
    pins = dict(a[0])
    for c,t in b[0].items():
        if c in pins and pins[c] != t:
            return False
        pins[c] = t
    if len(set(pins.values())) != len(pins):
        return False
    normal = set()
    for c in a[1].keys() | b[1].keys():
        times = a[1].get(c,set()) | b[1].get(c,set())
        if any((t+1)%83 in times for t in times):
            return False
        if c in pins:
            normal.update((pins[c]-t)%83 for t in times)
    return not (normal & {0,1,81} or any((h+1)%83 in normal for h in normal))


def solve(rows,n):
    opts = [[(m,tr) for m in range(-1,n) if compatible(tr:=trace(row[:n],m),tr)] for row in rows]
    def visit(remaining,chosen):
        if not remaining:
            return dict(chosen)
        j = min(remaining,key=lambda i:len(remaining[i]))
        for m,tr in remaining[j]:
            rest = {i:[v for v in group if compatible(tr,v[1])] for i,group in remaining.items() if i!=j}
            if all(rest.values()):
                witness = visit(rest,chosen+[(j,m)])
                if witness is not None:
                    return witness
        return None
    return visit(dict(enumerate(opts)),[])


def main():
    source=HERE.parent/'data/corpus.json'
    rows=[r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    rng=random.Random(1860)
    deck=rng.sample(range(83),83)
    plants=[]; truth=[]
    for j in range(9):
        mark=rng.randrange(-1,40)
        plant=[deck[(i+int(mark>=0 and i>mark)+(0 if i==mark else rng.choice(range(2,80,2))))%83] for i in range(40)]
        plants.append(plant)
        truth.append(trace(plant,mark))
    assert all(compatible(a,b) for a,b in itertools.product(truth,repeat=2))
    assert solve(plants,40) is not None
    # Monotone feasibility: restriction to a shorter prefix preserves a schedule.
    lo,hi=0,41
    runs={}
    while hi-lo>1:
        n=(hi+lo)//2
        w=solve(rows,n)
        runs[n]=w
        if w is None: hi=n
        else: lo=n
    cores=[]
    if hi<=40:
        for size in range(1,len(rows)+1):
            for ids in itertools.combinations(range(len(rows)),size):
                if any(set(core)<=set(ids) for core in cores):
                    continue
                if solve([rows[i] for i in ids],hi) is None:
                    cores.append(ids)
    return dict(minimal_panel_sets=cores,last_feasible=lo,first_impossible=hi if hi<=40 else None,runs=runs,
                frame='body [0,n) = header-inclusive [1,n+1); -1 means no trigger',
                plant_key=hashlib.sha256(bytes(deck)).hexdigest(),plant_seed=1860,
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main()))

