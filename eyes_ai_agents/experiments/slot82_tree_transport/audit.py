from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
raw = json.loads(source.read_bytes())["full"]
saved = json.loads((here/"result.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest

nodes = {}
for row in raw.values():
    for i in range(1,len(row)):
        prefix=tuple(row[1:i+1])
        nodes.setdefault(prefix,len(nodes)+1)


def shared(a,b):
    count=0
    for x,y in zip(a[:-1],b[:-1]):
        if x!=y:
            break
        count+=1
    return count


def origin(full,k,sites):
    p = sites[nodes[full]]
    for i in range(len(full)-1,k,-1):
        r=sites[nodes[full[:i]]]
        left=list(range(r,83))+list(range(r))
        left.insert(41,left.pop(1))
        p=left[(p-r-2)%83]
    return p


checks=[]
for a,b in combinations(nodes,2):
    k=shared(a,b)
    x,y=len(a)-1-k,len(b)-1-k
    equal=a[-1]==b[-1]
    if (equal and x+y<=6) or (not equal and x+y<=4 and (x*y>0 or x==y==0)):
        checks.append((a,b,k,equal))
assert len(nodes)==918
assert len(checks)==144
for name,result in saved["results"].items():
    assert result["equal"]==sum(c[-1] for c in checks)==68
    assert result["unequal"]==len(checks)-result["equal"]==76
    if "sites" in result:
        sites={int(k):v for k,v in result["sites"].items()}
        occupied=sorted(set(sites.values()))
        assert len(occupied)==1 or all((b-a)%83>=4 for a,b in zip(occupied,occupied[1:]+occupied[:1]))
        for a,b,k,equal in checks:
            assert (origin(a,k,sites)==origin(b,k,sites))==equal
    print(name,result["status"])
print("PASS: literal prefix-pair inventory and available witnesses")
