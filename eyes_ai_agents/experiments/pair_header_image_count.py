"""Independent header-image counting certificate, allowing both orientations."""
from collections import Counter
from itertools import combinations,permutations
from pathlib import Path
from hashlib import sha256
import json


def canonical_edges(history,limit):
    if len(history)==limit:
        yield history
        return
    used=max((max(e) for e in history),default=0)
    for a,b in combinations(range(min(12,used+2)+1),2):
        if (a,b) in history or (b>used+1 and a!=used+1):continue
        yield from canonical_edges(history+[(a,b)],limit)


def header_images(edges):
    # Five static header commands plus both orientations of every pair.
    # Counting both can only help the fit; the sorted-slot rule permits one.
    seen=Counter({tuple(edges):5})
    for a,b in permutations(range(1,13),2):
        g={0:a,a:b,b:0}
        seen[tuple(tuple(sorted((g.get(x,x),g.get(y,y)))) for x,y in edges)]+=1
    return seen


def feasible(rows,physical):
    demands=Counter(rows)
    lists=[]
    for row,count in demands.items():
        opts=[target for target,capacity in physical.items() if capacity>=count]
        if not opts:return False
        lists.append((row,opts))
    lists.sort(key=lambda item:len(item[1]))
    def rec(i,d):
        if i==len(lists):return True
        row,opts=lists[i]
        for target in opts:
            f=d.copy()
            if all(f.setdefault(k,v)==v for k,v in zip(row,target)) and len(f)==len(set(f.values())) and rec(i+1,f):return True
        return False
    return rec(0,{})


def check(p,cols):
    rows=[tuple(r[i] for i in cols) for r in p.values()]
    # Each varying column is normal, and the selected columns are
    # pairwise different in at least one row, forcing distinct ghost edges.
    assert all(len(set(c))>1 for c in zip(*rows))
    assert len(set(zip(*rows)))==len(cols)
    for index,edges in enumerate(canonical_edges([],len(cols)),1):
        if feasible(rows,header_images(edges)):return dict(feasible=True,tested=index)
    return dict(feasible=False,tested=index)


if __name__=='__main__':
    src=Path('data/corpus.json')
    p=json.loads(src.read_bytes())['full']
    out={}
    for n in (2,3,4):
        for cols in combinations(range(3,7),n):
            out[str(cols)]=check(p,cols)
            print(cols,out[str(cols)],flush=True)
        if any(not v['feasible'] for v in out.values()):break
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,Path(__file__))}),indent=1))
