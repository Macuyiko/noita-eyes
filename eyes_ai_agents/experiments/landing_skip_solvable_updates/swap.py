import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
DOUBLING = [pow(2,j,P) for j in range(82)]


def cross(u):
    lookup = [(x+u)%P for x in range(P)]
    lookup[0],lookup[1] = lookup[1],lookup[0]
    forbidden = set()
    for x,c in enumerate(lookup):
        direct = (c-x)%P
        forbidden.add(direct)
        if c!=x:
            forbidden.add(direct*42%P)
            forbidden.add((lookup[c]-x)%P)
    return lookup,forbidden


def largest(forbidden):
    def choose(candidates):
        return min(candidates,key=lambda x:(-len(x),x))
    possible = []
    for first in (0,1):
        if first and 1 in forbidden:
            continue
        partial = {first:(1,) if first else ()}
        for label in DOUBLING[1:]:
            keep = {0:choose(partial.values())}
            if 0 in partial and label not in forbidden:
                keep[1] = (*partial[0],label)
            partial = keep
        possible.extend(values for last,values in partial.items() if not (last and first))
    book = list(choose(possible))
    if 0 not in forbidden:
        book.append(0)
    return sorted(book)


def main():
    path = HERE/"swap.json"
    assert not path.exists() and len(set(DOUBLING))==82
    candidates = []
    for u in range(P):
        _,forbidden = cross(u)
        book = largest(forbidden)
        assert not set(book)&forbidden and not any(v and 2*v%P in book for v in book)
        candidates.append(dict(shift=u,forbidden=sorted(forbidden),ordinary=book,
                               capacity=1+len(book)))
    best = max(c["capacity"] for c in candidates)
    winners = [c["shift"] for c in candidates if c["capacity"]==best]
    inputs = [HERE/"SWAP_PLAN.md",Path(__file__).resolve()]
    meta = dict(maximum=best,shifts=winners,cases=candidates,hashes={
        p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs})
    path.write_text(json.dumps(meta,indent=2)+"\n",encoding="ascii")
    print(best,winners)


if __name__=="__main__":
    main()
