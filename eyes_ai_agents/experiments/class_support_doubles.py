"""Sharp tradeoff between common shuffle support and the count of double-producing bigrams."""
from itertools import permutations, product
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent


def optimum(n,groups,b):
    k=sum(groups);reserve=n-k
    best=None
    for m in range(max(0,b-reserve),min(k,b)+1):
        for r in range(max(0,b-k),min(b,reserve)+1):
            outside=max(0,(k-m)-(reserve-r))
            inside=max(0,m-sum(min(a,r) for a in groups))
            point=(outside+inside,m,r)
            if best is None or point<best:best=point
    return best


def key(n,groups,b):
    count,m,r=optimum(n,groups,b)
    k=sum(groups);heads=list(range(k));reserve=list(range(k,n))
    classes=[];lo=0
    for a in groups:
        classes.append(heads[lo:lo+a]);lo+=a
    # Allocate exceptional sources first within each row's reserve capacity.
    ordered=[h for bank in classes for h in bank[:r]]+[h for bank in classes for h in bank[r:]]
    block=ordered[:m]+reserve[:b-m]
    exits=reserve[:r]+heads[:b-r]
    complement=sorted(set(range(n))-set(block))
    available=sorted(set(range(n))-set(exits),key=lambda h:h<k)
    outer=dict(zip(complement,available))
    rows=[];bad=[]
    for bank in classes:
        own=[h for h in bank if h in block]
        others=[h for h in block if h not in own]
        move={**outer,**dict(zip(own+others,exits))}
        row=[move[h] for h in range(n)]
        assert sorted(row)==list(range(n))
        bad.extend((h,row[h]) for h in bank if row[h]<k)
        rows.append(row)
    assert len(bad)==count
    assert sum(len({row[h] for row in rows})>1 for h in range(n))<=b
    return dict(bigrams=bad,rows=rows)


def main():
    src=HERE.parent/'data/corpus.json';data=json.loads(src.read_bytes())['full']
    assert len(set(c for row in data.values() for c in row))==83
    assert all(a!=b for row in data.values() for a,b in zip(row,row[1:]))
    checks=0
    for n,groups in [(3,(1,1)),(4,(2,1)),(4,(1,1,1)),(5,(2,2)),(5,(3,1))]:
        brute=[999]*(n+1)
        for rows in product(permutations(range(n)),repeat=len(groups)):
            support=sum(len({row[h] for row in rows})>1 for h in range(n))
            bad=0;lo=0
            for row,a in zip(rows,groups):
                bad+=sum(row[h]<sum(groups) for h in range(lo,lo+a));lo+=a
            brute[support]=min(brute[support],bad)
        for b in range(n+1):
            assert min(brute[:b+1])==optimum(n,groups,b)[0]
            key(n,groups,b);checks+=1
    original=(25,25,10);trade=[]
    for b in range(84):
        w=key(83,original,b)
        trade.append(len(w['bigrams']))
    changes={}
    for a in range(1,24):
        for b in range(1,24):
            g=(a,b,60-a-b)
            if not 1<=g[2]<=23:continue
            moves=sum(max(0,x-y) for x,y in zip(original,g))
            # With zero bad bigrams, shrinking the support to just its readable
            # sources is always possible by the same constructive allocation.
            support=next(37+r for r in range(24) if 37+r<=sum(min(x,r) for x in g))
            if moves not in changes or support<changes[moves][0]:changes[moves]=(support,g)
    best=84;front=[]
    for moves,(b,g) in sorted(changes.items()):
        if b<best:
            front.append([moves,b,g]);best=b
            assert not key(83,g,b)['bigrams']
    smallest=trade.index(min(trade))
    alphabet="ABCDEFGHIJKLMNOPQRSTUVXYZabcdefghijklmnopqrstuvxyz1234567890"
    assert len(alphabet)==60
    rare_rows=[];bad=[]
    for bank in (range(25),range(25,50),range(50,60)):
        self_edges=[h for h in bank if alphabet[h] in "QXqx"]
        assignments={h:h for h in self_edges}
        assignments.update(zip([h for h in bank if h not in assignments],range(60,83)))
        unused=iter(sorted(set(range(83))-set(assignments.values())))
        move=[assignments[h] if h in assignments else next(unused) for h in range(83)]
        assert sorted(move)==list(range(83))
        rare_rows.append(move)
        bad.extend(alphabet[h]+alphabet[move[h]] for h in bank if move[h]<60)
    assert sorted(bad)==sorted(["QQ","XX","qq","xx"])
    output=dict(coords='all nine raw0 panels, 1036 observations; only alphabet cardinality and zero adjacent repeats used',checks=checks,
        case_preserving_example=dict(alphabet=alphabet,rows=rare_rows,bigrams=bad),by_support=trade,smallest_for_four=smallest,minimum_key=key(83,original,smallest),no_doubles_frontier=front,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
    print(checks,[(b,trade[b]) for b in (0,16,32,48,smallest,83)],front)


if __name__=='__main__':main()
