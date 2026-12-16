"""Exact opening-state census for seven pair commands and five static auxiliaries."""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
START=tuple(range(13))
SHAPES=[
    [(1,2),(1,3),(1,4),(5,6),(7,8),(9,10),(11,12)],
    [(1,2),(2,3),(3,4),(5,6),(7,8),(9,10),(11,12)],
    [(1,2),(2,3),(4,5),(5,6),(7,8),(9,10),(11,12)],
]


def signature(edges):
    parts=[]
    left=set(range(1,13))
    while left:
        group={min(left)}
        while True:
            more=group|{x for e in edges if group.intersection(e) for x in e}
            if more==group:break
            group=more
        left-=group
        internal=[e for e in edges if e[0] in group]
        parts.append(min(tuple(sorted((order.index(a),order.index(b)) for a,b in internal))
                         for order in permutations(group)))
    return tuple(sorted(parts))


def action(state,edge):
    i,j=edge
    label=tuple(sorted((state[i],state[j])))
    new=list(state)
    new[0],new[i],new[j]=state[i],state[j],state[0]
    return label,tuple(new)


def measures(edges):
    from functools import lru_cache
    @lru_cache(None)
    def options(state):
        return dict(action(state,e) for e in edges)

    def choices(states,used,free_aux):
        common=set.intersection(*(set(options(d)) for d in set(states)))-used
        for v in sorted(common):
            yield v,tuple(options(d)[v] for d in states),used|{v},free_aux
        if free_aux:
            yield None,states,used,free_aux-1

    data=defaultdict(lambda:Counter())
    best=10
    witness=None
    for n in range(4,8):
        for hs in combinations(edges,n):
            header,changed=zip(*(action(START,h) for h in hs))
            states=changed+(START,)*(9-n)
            for first,d1,u1,cap1 in choices(states,set(header),5-(9-n)):
                for second,d2,u2,cap2 in choices(d1,u1,cap1):
                    key=f'{n}/{int(first is None)}{int(second is None)}'
                    distinct=len(set(d2))
                    data[key][str(distinct)]+=1
                    # One fresh output must cover three panels, another six.
                    # Headers have not been assigned panel names. Bit masks describe
                    # which of the nine states can read a particular label.
                    masks=defaultdict(int)
                    for i,st in enumerate(d2):
                        for label in options(st).keys()-u2:masks[label]|=1<<i
                    for a in range(cap2):masks[a]=511
                    works=any(m.bit_count()>=3 and k.bit_count()>=6 and m|k==511
                              for x,m in masks.items() for y,k in masks.items() if x!=y)
                    if works:
                        data[key]['extends']+=1
                        data[key]['extends_'+str(distinct)]+=1
                        if distinct<best:
                            best=distinct
                            witness=dict(edges=edges,normal_headers=hs,first=first,second=second,states=d2)
    return dict(cases=dict(data),min_extended=best,witness=witness)


def main():
    src=ROOT/'data/corpus.json'
    rows=json.loads(src.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    assert len({r[0] for r in rows.values()})==9
    assert all(r[1:3]==[66,5] for r in rows.values())
    assert Counter(r[3] for r in rows.values())=={48:3,49:6}
    assert len({r[i] for r in rows.values() for i in range(4)})==13
    reps={}
    for shape in SHAPES:
        for flips in product(range(2),repeat=7):
            edges=tuple(e[::-1] if f else e for e,f in zip(shape,flips))
            reps.setdefault(signature(edges),edges)
    results=[measures(e) for e in reps.values()]
    print('graphs',len(reps),'minimum per graph',[r['min_extended'] for r in results])
    out=dict(results=results,orientations=384,coords='raw0 inclusive; [0,3) fitted, previously seen raw3 structural extension, no plaintext ties',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':main()
