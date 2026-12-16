"""Independent sets forced by identical class-to-reserve stars."""
import hashlib
import itertools
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]


def graph(rows,n):
    allowed=[((1<<n)-1)^(1<<x) for x in range(n)]
    for row in rows:
        for x,y in zip(row,row[1:]):
            allowed[x] &= ~(1<<y)
            allowed[y] &= ~(1<<x)
    return allowed


def independent(allowed,k):
    # Enumerate each k-clique of the nonadjacency graph once.
    order=sorted(range(len(allowed)),key=lambda x:allowed[x].bit_count())
    def visit(candidates,need,group):
        if need==0:
            yield group
            return
        for x in order:
            if candidates.bit_count()<need:
                return
            bit=1<<x
            if candidates&bit:
                candidates ^= bit
                yield from visit(candidates&allowed[x],need-1,group|bit)
    return visit((1<<len(allowed))-1,k,0)


def checks():
    rng=random.Random(1395)
    for _ in range(25):
        rows=[rng.sample(range(10),10) for _ in range(2)]
        allowed=graph(rows,10)
        truth={sum(1<<x for x in subset) for subset in itertools.combinations(range(10),4)
               if all(allowed[x]>>y&1 for x,y in itertools.combinations(subset,2))}
        assert set(independent(allowed,4))==truth
    for _ in range(12):
        deck=rng.sample(range(83),83)
        # 14 full stars and nine stars with two heads give exactly 60 heads.
        parts=[4]*14+[3]*9
        states=[]
        p=0
        for size in parts:
            states.append(deck[p:p+size])
            p+=size
        initial=states
        rows=[]
        for _ in range(9):
            states=[s.copy() for s in initial]
            row=[]
            for _ in range(120):
                j=rng.randrange(23)
                h=rng.randrange(1,len(states[j]))
                row.append(states[j][h])
                for s in states:
                    if h<len(s):
                        s[0],s[h]=s[h],s[0]
            rows.append(row)
        allowed=graph(rows,83)
        for i in range(4):
            assert all(allowed[a[i]]>>b[i]&1 for a,b in itertools.combinations(initial[:14],2))


def packing(groups,need,minimum=0,used=0):
    if not need:
        return []
    for i in range(minimum,len(groups)):
        if not groups[i]&used:
            result=packing(groups,need-1,i+1,used|groups[i])
            if result is not None:
                return [groups[i],*result]
    return None


if __name__=='__main__':
    checks()
    corpus=ROOT/'data/corpus.json'
    data=json.loads(corpus.read_text())['full']
    results={}
    for start in (0,1):
        allowed=graph([r[start:] for r in data.values()],83)
        groups=list(independent(allowed,14))
        quartet=packing(groups,4)
        results[start]=dict(groups=len(groups),quartet=quartet)
        print(start,len(groups),quartet,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='raw zero-based header-inclusive; shared reset raw0/raw1 to end',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [corpus,Path(__file__)]})))
