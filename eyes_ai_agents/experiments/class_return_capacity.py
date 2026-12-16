"""Sharp count of lag-two returning input triples under universal no doubles."""
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def partitions(total, count, maximum):
    if count == 0:
        if total == 0:
            yield ()
        return
    for first in range((total+count-1)//count, min(maximum,total-count+1)+1):
        for tail in partitions(total-first,count-1,first):
            yield (first,*tail)


def bound(n, sizes):
    # Each class i sends s_i distinct read heads into the reserve. Class j
    # must bring >=s_j reserve slots back. Two such sets in R slots intersect
    # in at least max(0,s_i+s_j-R) slots. Each overlap yields one last input
    # for each of the s_j possible middle inputs. Nested/opposite sets attain
    # every intersection minimum simultaneously.
    r=n-sum(sizes)
    assert max(sizes)<=r
    return sum(b*max(0,a+b-r) for a in sizes for b in sizes)


def build(n,sizes):
    k=sum(sizes)
    rows=[]
    cls=[]
    start=0
    for j,s in enumerate(sizes):
        cls += [j]*s
        row=[None]*n
        source=list(range(start,start+s))+list(range(n-s,n))
        destination=list(range(k,k+s))+list(range(start,start+s))
        for x,y in zip(source,destination):
            row[x]=y
        spare_heads=iter(sorted(set(range(k))-set(range(start,start+s))))
        for x in range(k):
            if row[x] is None:
                row[x]=next(spare_heads)
        spare_reserve=iter(sorted(set(range(k,n))-set(range(k,k+s))))
        for x in range(k,n):
            if row[x] is None:
                row[x]=next(spare_reserve)
        assert sorted(row)==list(range(n))
        rows.append(row)
        start+=s
    return rows,cls


def hits(rows,cls):
    k=len(cls)
    out=0
    for x,y in itertools.product(range(k),repeat=2):
        pos=rows[cls[x]][x]
        assert pos>=k
        out+=rows[cls[y]][pos]<k
    return out


def tiny():
    cases=0
    for n,k,c in [(4,2,2),(4,3,3),(5,3,2),(5,4,2),(5,3,1)]:
        for sizes in partitions(k,c,n-k):
            cls=[i for i,s in enumerate(sizes) for _ in range(s)]
            perms=list(itertools.permutations(range(n)))
            options=[[p for p in perms if all(p[x]>=k for x in range(k) if cls[x]==i)] for i in range(c)]
            optimum=min(hits(rows,cls) for rows in itertools.product(*options))
            assert optimum==bound(n,sizes)==hits(*build(n,sizes))
            cases+=1
    return cases


if __name__=='__main__':
    cases=tiny()
    path=ROOT/'data/corpus.json'
    panels=json.loads(path.read_text())['full']
    observations={}
    for start in [0,1]:
        rows=[r[start:] for r in panels.values()]
        observations[start]=dict(opportunities=sum(len(r)-2 for r in rows),
            hits=sum(x==y for r in rows for x,y in zip(r,r[2:])))
    inventory={}
    for k,c in [(37,2),(60,3),(60,4),(60,5),(60,6)]:
        parts=list(partitions(k,c,83-k))
        values=[bound(83,s) for s in parts]
        best=min(values)
        sizes=parts[values.index(best)]
        rows,cls=build(83,sizes)
        assert hits(rows,cls)==best
        # Independently enumerate actual three reads, moving whole decks.
        # Two initial swap-independent permutations act on labels in sequence.
        physical=0
        for x in range(k):
            deck=sorted(range(83),key=rows[cls[x]].__getitem__)
            for j,size in enumerate(sizes):
                following=[deck[i] for i in sorted(range(83),key=rows[j].__getitem__)]
                physical+=size*following[:k].count(x)
        assert physical==best
        inventory[f'{k}/{c}']=dict(partitions=len(parts),minimizing_sizes=sizes,
            num_minimizers=values.count(best),minimum=best,denominator=k**3,
            key_sha256=hashlib.sha256(json.dumps([cls,rows]).encode()).hexdigest())
    report=dict(observed=observations,inventory=inventory,tiny_exhaustive_cases=cases,
                coordinates='raw0 or raw1 to end; count within each panel only; retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report))
    print(observations)
    print([(k,v['minimum'],v['denominator'],v['minimizing_sizes'],v['num_minimizers']) for k,v in inventory.items()])
