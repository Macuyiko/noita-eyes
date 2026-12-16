from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def failure(pairs,involution):
    forward = {}
    backward = {}
    for i,(a,b) in enumerate(pairs):
        additions = ((a,b),(b,a)) if involution else ((a,b),)
        for x,y in additions:
            if forward.setdefault(x,y)!=y or backward.setdefault(y,x)!=x:
                return i
    return None


def planted():
    rng = Random(55812)
    reset = rng.sample(range(83),83)
    classes = [0,1,0,1,0,1,0,1]
    stem = [rng.randrange(8) for _ in range(5)]
    tail = [rng.randrange(8) for _ in range(12)]
    rows = []
    for h in (0,1,2):
        deck = reset.copy()
        row = []
        for head in stem+[h]+tail:
            row.append(deck[head])
            deck = deck[-26:]+deck[:-26]
            if classes[head]:
                deck[8:] = reversed(deck[8:])
        rows.append(row)
    assert rows[0][6:]==rows[2][6:]
    assert all(failure(list(zip(a[6:],b[6:])),True) is None
               for a,b in combinations(rows,2))
    negative = [(0,1),(1,2)]
    assert failure(negative,False) is None and failure(negative,True)==1
    return sha256(bytes(reset+classes)).hexdigest()


def scan(rows):
    result = []
    for (a,left),(b,right) in combinations(rows.items(),2):
        stop = min(len(left),len(right))
        split = next((i for i in range(1,stop) if left[i]!=right[i]),stop)
        if split<6 or split==stop:
            continue
        start,end = split+1,min(split+13,stop)
        pairs = list(zip(left[start:end],right[start:end]))
        bijection = failure(pairs,False)
        involution = failure(pairs,True)
        result.append(dict(panels=[a,b],split=split,span=[start,end],
                           bijection=None if bijection is None else start+bijection,
                           involution=None if involution is None else start+involution))
    return result


source = ROOT/"data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
plant_hash = planted()
result = scan(rows)
assert result==scan({n:[(17*x+5)%83 for x in row] for n,row in rows.items()})
strict = [r for r in result if r["involution"] is not None and
          (r["bijection"] is None or r["involution"]<r["bijection"])]
for record in strict:
    print(record)
print("Pairs",len(result),"strictly earlier involution failures",len(strict))
paths = (source,HERE/"ISOLATED_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"isolated_result.json").write_text(json.dumps(dict(result=result,hashes=hashes,
    plant_hash=plant_hash),indent=2)+"\n")
