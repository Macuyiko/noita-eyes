from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
records = {}
for name in ("bitvector","factored","flips","rotation"):
    record = json.loads((here/(name+"_result.json")).read_bytes())
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
    records[name] = record
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
rotation = records["rotation"]


def impossible(row):
    initial = {}
    for t,label in enumerate(row):
        places = {(slot-39*t)%83 for slot in range(39)}
        initial[label] = initial.get(label,places)&places
    return {label for label,places in initial.items() if not places}


total = 0
for name,record in rotation["full"].items():
    body = raw[name][1:]
    for a,b in record["intervals"]:
        assert impossible(body[a:b+1])
        assert not impossible(body[a+1:b+1]) and not impossible(body[a:b])
    assert len(record["hits"])==len(record["dual"])
    assert all(b<=c for (_,b),(c,_) in zip(record["dual"],record["dual"][1:]))
    total += len(record["dual"])
assert total==21
for name,label,points in (("W1",64,(54,59,68)),("E2",77,(61,73,100))):
    assert all(raw[name][i]==label for i in points)
    masks = [{(slot-39*i)%83 for slot in range(39)} for i in points]
    assert all(a&b for a,b in combinations(masks,2))
    assert not set.intersection(*masks)
assert all(case["bound"]==2 for case in rotation["tied"].values())
print("PASS: exact three-occurrence conflicts and 21 disjoint reversal intervals")
