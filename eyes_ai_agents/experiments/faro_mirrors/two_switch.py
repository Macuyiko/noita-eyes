"""How much coordinate alignment can two differing interleaves restore?"""
from itertools import product, combinations
import hashlib
import json
from pathlib import Path
from one_break import CORPUS,HERE,tokens


def faro(x,b):
    return 2*(x%41)+((x//41)^b)


def images(bits):
    p=list(range(82))
    for b in bits:
        p=[faro(x,b) for x in p]
    return p


def main():
    d=json.loads(CORPUS.read_bytes())['full']
    ranges=[]
    for l,u in [(29,33),(37,50)]:
        counts=set()
        for top in set(range(83))-{66}:
            order=[top]+[x for x in range(83) if x!=top]
            x,y=[tokens(d[n][1:u],order)[l-1:] for n in ('E1','W1')]
            counts.add(len({a for a,b in zip(x,y) if a==b}))
        ranges.append([min(counts),max(counts)])
    hist=[]
    for k in range(11):
        freq={}
        for bits in product(range(2),repeat=k):
            w=images(bits)
            # W maps the adjacent pairs created at the first disagreement.
            # The second disagreement cancels their action on the subset
            # now paired half a packet apart.
            fixed=2*sum(abs(w[j]-w[j+1])==41 for j in range(0,82,2))
            freq[fixed]=1+freq.get(fixed,0)
            if k<=6:
                for a,b in product(range(2),repeat=2):
                    left=images((a,*bits,b))
                    right=images((1-a,*bits,1-b))
                    assert sum(x==y for x,y in zip(left,right))==fixed
        hist.append(freq)
    pairs=list(combinations(range(25,37),2))
    # Same inputs on both literal islands. No switch may occur on an island.
    survivors=[]
    for a,b in pairs:
        if any(29<=t<33 for t in (a,b)):
            continue
        if a<29<=b and ranges[0][0]>0:
            continue
        needed=max(ranges[1][0],ranges[0][0] if b<29 else 0)
        if max(hist[b-a-1])>=needed:
            survivors.append((a,b))
    print('aligned token counts',ranges,'max fixed',[max(v) for v in hist],
          'pair survivors',survivors,flush=True)
    files=[CORPUS,Path(__file__),HERE/'one_break.py']
    (HERE/'two_switch.json').write_text(json.dumps(dict(ranges=ranges,histogram=hist,
        pair_survivors=survivors, coordinates='raw0-based; common reset before raw1. E1/W1 only',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=2)+'\n')


if __name__=='__main__':
    main()
