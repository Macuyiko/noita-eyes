from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
local = here/"local.json"
rows = json.loads(source.read_bytes())["full"]
saved = json.loads(local.read_bytes())
pairs = [(a[1],b[1]) for a,b in saved["results"]["E2_11"]["core"]]
assert all(b-a==35 and 46<=a<=68 for a,b in pairs)
row = rows["E2"]


def last_moves(t):
    p = max(i for i in range(1,t) if row[i]==row[t])
    return p,{max(i for i in range(p+1,t) if row[i]==v) for v in set(row[p+1:t])}


def solve(pairs):
    lefts,rights = zip(*(tuple(map(last_moves,pair)) for pair in pairs))
    assert all(len(x)+len(y)<82 for (_,x),(_,y) in zip(lefts,rights))
    coefficients = []
    for (_,a),(_,b) in zip(lefts,rights):
        coefficients.append({k:int(k in b)-int(k in a) for k in a|b})
    cells = set().union(*(set(c) for c in coefficients))
    anchors = sorted({p for p,_ in lefts+rights})
    columns = Counter(tuple(c.get(i,0) for c in coefficients) for i in cells-set(anchors))
    types = sorted(((v,n) for v,n in columns.items() if any(v)),key=lambda x:-sum(map(abs,x[0])))
    bounds = [([0]*len(pairs),[0]*len(pairs))]
    for v,n in reversed(types):
        lo,hi = bounds[-1]
        bounds.append(([x+min(0,k*n) for x,k in zip(lo,v)],
                       [x+max(0,k*n) for x,k in zip(hi,v)]))
    bounds.reverse()

    @lru_cache(None)
    def match(i,target):
        lo,hi = bounds[i]
        if not all(a<=t<=b for a,t,b in zip(lo,target,hi)):
            return False
        if i==len(types):
            return True
        v,n = types[i]
        return any(match(i+1,tuple(t-k*d for t,d in zip(target,v))) for k in range(n+1))

    count = 0
    for bits in product((0,1),repeat=len(anchors)):
        f = dict(zip(anchors,bits))
        if any(f[a]!=f[b] for (a,_),(b,_) in zip(lefts,rights)):
            continue
        target = tuple((len(y)-len(x))*(1-f[a])-sum(c.get(i,0)*f[i] for i in anchors)
                       for (a,x),(b,y),c in zip(lefts,rights,coefficients))
        count += match(0,target)
    return dict(possible_anchor_assignments=count,types=len(types),cache=match.cache_info().currsize)


results = [solve(pairs)]+[solve(pairs[:i]+pairs[i+1:]) for i in range(len(pairs))]
assert results[0]["possible_anchor_assignments"]==0
while len(pairs)>1:
    candidates = [pairs[:i]+pairs[i+1:] for i in range(len(pairs))]
    smaller = next((part for part in candidates if solve(part)["possible_anchor_assignments"]==0),None)
    if smaller is None:
        break
    pairs = smaller
results = [solve(pairs)]+[solve(pairs[:i]+pairs[i+1:]) for i in range(len(pairs))]
assert all(x["possible_anchor_assignments"] for x in results[1:])
paths = (source,local,here/"AUDIT_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"audit.json").write_text(json.dumps(dict(results=results,pairs=pairs,hashes=hashes),indent=2)+"\n")
print("PASS: independent rank equations",pairs,results)
