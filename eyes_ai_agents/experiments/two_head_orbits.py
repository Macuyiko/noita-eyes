"""All cycle types of a fixed position permutation observed at at most two heads."""
import hashlib
import json
from pathlib import Path
from class_return_capacity import ROOT


def match(cells):
    owner={}
    def add(c,seen):
        for pos in cells[c]-seen:
            seen.add(pos)
            if pos not in owner or add(owner[pos],seen):
                owner[pos]=c
                return True
        return False
    return all(add(c,set()) for c in sorted(cells,key=lambda c:len(cells[c])))


def fits(seq,first,second,offset):
    # second=0 denotes two different heads on the same orbit.
    cells={}
    for t,z in enumerate(seq):
        pos={(-t)%first, (offset-t)%first if second==0 else first+(-t)%second}
        if z in cells:
            cells[z]&=pos
            if not cells[z]:
                return False
        else:
            cells[z]=pos
    return match(cells)


def layouts(n):
    for period in range(2,n+1):
        for delta in range(1,period//2+1):
            yield period,0,delta
    for a in range(1,n):
        for b in range(a,n-a+1):
            yield a,b,0


if __name__=='__main__':
    import random
    rng=random.Random(1409)
    configs=list(layouts(43))
    for a,b,k in rng.sample(configs,50):
        ids=list(range(a+b))
        rng.shuffle(ids)
        seq=[ids[rng.choice([(-t)%a,(k-t)%a if b==0 else a+(-t)%b])] for t in range(24)]
        assert fits(seq,a,b,k)
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    reports={}
    for p,n in [('E1',24),('E4',20)]:
        row=data[p][1:n+1]
        result=[s for s in configs if fits(row,*s)]
        prefixes=[sum(fits(row[:j],*s) for s in configs) for j in range(1,n+1)]
        reports[p]=dict(survivors=result,prefix_counts=prefixes)
        print(p,len(configs),len(result),prefixes,flush=True)
    me=Path(__file__).resolve()
    me.with_suffix('.json').write_text(json.dumps(dict(results=reports,plants=50,seed=1409,
        coords='E1 raw[1:25), E4 raw[1:21); inferred common inputs conditional; two read heads on any permutation of <=43 slots',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,me]})))
