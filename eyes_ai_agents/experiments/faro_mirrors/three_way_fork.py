"""Exact local Hamming minimum for a common optional transposition per step."""
import hashlib
import itertools
import json
import random
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def canonical(rows):
    ids={}
    return tuple(tuple(ids.setdefault(x,len(ids)) for x in row) for row in rows)


def partitions(row):
    return canonical([row])[0]


def transitions(rows,n,normalize):
    # At the current read, equal heads choose equal classes. Quotient by a
    # common post-update relabeling so that panel zero always chooses bit zero.
    first,*tail=rows
    labels=sorted(set(first)-{first[0]})
    reachable=set()
    for bits in itertools.product((0,1),repeat=len(labels)):
        choices=dict(zip(labels,bits))
        changed=[choices.get(x,0) for x in first]
        if not any(changed):
            reachable.add(canonical(tail) if normalize else tuple(tail))
            continue
        if normalize:
            used={x for row in tail for x in row}
            # One fresh endpoint covers every swap with one unseen endpoint;
            # two fresh endpoints leave the suffix unchanged.
            universe=sorted(used|set(sorted(set(range(n))-used)[:2]))
        else:
            universe=range(n)
        for a,b in itertools.combinations(universe,2):
            after=tuple(tuple((b if x==a else a if x==b else x) if bit else x
                              for bit,x in zip(changed,row)) for row in tail)
            reachable.add(canonical(after) if normalize else after)
    return reachable


def solve(rows,n,normalize=True):
    @lru_cache(None)
    def visit(state):
        first=state[0]
        here=sum(a!=b for a,b in itertools.combinations(first,2))
        pattern=partitions(first)
        if len(state)==1:
            return here,{(pattern,)}
        best=10**6
        traces=set()
        for nxt in transitions(state,n,normalize):
            score,tails=visit(nxt)
            if score<best:
                best=score
                traces.clear()
            if score==best:
                traces.update((pattern,)+t for t in tails)
        return here+best,traces
    result=visit(canonical(rows) if normalize else tuple(rows))
    return dict(minimum=result[0],patterns=sorted(result[1]),states=visit.cache_info().currsize)


def check():
    rng=random.Random(1378)
    for _ in range(40):
        rows=[tuple(rng.randrange(6) for _ in range(3)) for _ in range(4)]
        a,b=solve(rows,6),solve(rows,6,False)
        assert a['minimum']==b['minimum'] and a['patterns']==b['patterns']
    for _ in range(20):
        n=10
        base=rng.sample(range(n),n)
        alt=base.copy()
        alt[1],alt[5]=alt[5],alt[1]
        cls=rng.choices(range(2),k=n)
        pt=[tuple(rng.randrange(n) for _ in range(3)) for _ in range(4)]
        decks=[list(range(n)) for _ in range(3)]
        ct=[]
        for row in pt:
            ct.append(tuple(d[h] for d,h in zip(decks,row)))
            decks=[[d[i] for i in (alt if cls[h] else base)] for d,h in zip(decks,row)]
        actual=sum(a!=b for row in pt for a,b in itertools.combinations(row,2))
        assert solve(ct,n)['minimum']<=actual


if __name__=='__main__':
    check()
    path=ROOT/'data/corpus.json'
    data=json.loads(path.read_text())['full']
    names=['E1','W1','E2']
    assert len({tuple(data[p][1:25]) for p in names})==1
    rows=list(zip(*(data[p][25:29] for p in names)))
    joint=solve(rows,83)
    paired=[solve([(r[i],r[j]) for r in rows],83)['minimum'] for i,j in itertools.combinations(range(3),2)]
    clean=solve([(0,1,2),(3,4,5),(6,7,8),(9,10,11)],83)
    print('actual',joint,'pair minima',paired,'all-distinct control',clean['minimum'])
    output=dict(joint=joint,paired=paired,all_distinct_control=clean,coords='raw25:29; common state after raw1:25; panels E1 W1 E2',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
