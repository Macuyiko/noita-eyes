from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
records = {name:json.loads((here/(name+".json")).read_bytes()) for name in
           ("result","renamed_result","local_result","lazy_result")}
for record in records.values():
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
rows = [raw["W1"][40:96],raw["E2"][45:104]]


def origins(heads,classes):
    deck = list(range(83))
    seen = []
    for h in heads:
        assert 0<=h<39
        seen.append(deck[h])
        for _ in range(39):
            deck.insert(0,deck.pop())
        if classes[h]:
            deck[39:] = [deck[i] for i in range(82,38,-1)]
    return seen


for name,case in records["local_result"]["results"].items():
    gap = int(name)
    result = case["target"]
    if "heads" not in result:
        continue
    w,e = result["heads"]
    assert all(w[d+2*(d>=gap)]==w[30+d+2*(d>=gap)]==e[d]==e[35+d] for d in range(24))
    for p,row in enumerate(rows):
        origin = origins(result["heads"][p],result["classes"])
        checks = []
        for i,j in combinations(range(len(row)),2):
            equal = row[i]==row[j]
            if ((not equal and 2<=j-i<=4)
                    or (equal and 2<=j-i<=8 and row[i] not in row[i+1:j])):
                checks.append((i,j,equal))
                assert (origin[i]==origin[j])==equal
        assert len(checks)==result["pairs"][p]
        assert sum(equal for _,_,equal in checks)==result["repeats"][p]
        clashes = sum((origin[i]==origin[j])!=(row[i]==row[j])
                      for i,j in combinations(range(len(row)),2))
        print("Gap",gap,"panel",p,"omitted physical conflicts:",clashes)
left = records["local_result"]["results"]["11"]["target"]
right = records["local_result"]["results"]["12"]["target"]
assert left["heads"]==right["heads"] and left["classes"]==right["classes"]
print("PASS: four result files and independent short-transport replay")
