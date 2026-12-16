from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
record = json.loads((here/"isolated_result.json").read_bytes())
for path,digest in record["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]


def first_bad(left,right,reverse):
    relation = list(zip(left,right))
    for end in range(1,len(relation)+1):
        links = set(relation[:end])
        if reverse:
            links |= {(b,a) for a,b in links}
        if len({a for a,b in links})!=len(links) or len({b for a,b in links})!=len(links):
            return end-1
    return None


matched = []
for (a,x),(b,y) in combinations(rows.items(),2):
    split = next((i for i,(u,v) in enumerate(zip(x,y)) if i and u!=v),None)
    if split is None or split<6:
        continue
    start,stop = split+1,min(split+13,len(x),len(y))
    bijection,involution = (first_bad(x[start:stop],y[start:stop],r) for r in (False,True))
    matched.append(dict(panels=[a,b],split=split,span=[start,stop],
        bijection=None if bijection is None else start+bijection,
        involution=None if involution is None else start+involution))
assert matched==record["result"]
print("PASS: all 18 conditional split certificates")
print("W1/E2 raw[26:29):",rows["W1"][26:29],rows["E2"][26:29])
