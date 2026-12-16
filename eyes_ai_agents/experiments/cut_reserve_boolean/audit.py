from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
prior = json.loads((root/"experiments/cut_reserve_splits/result.json").read_bytes())
cases = saved["cases"]
expected = set()
for name,case in prior["results"].items():
    k,shift = map(int,name.split(","))
    if case["status"]!="UNKNOWN":
        continue
    if ((11<=k<=14 and saved["controls"]["8"]["original"]["status"]=="SAT")
            or ((k,shift)==(39,39) and saved["controls"]["39"]["original"]["status"]=="SAT")):
        expected.add(name)
assert set(cases)==expected
assert Counter(case["status"] for case in cases.values())==saved["counts"]
assert set(saved["checks"])=={name for name,case in cases.items() if case["status"]=="UNSAT"}


def read(row,k,shift,key):
    reset,classes = key
    positions = {card:slot for slot,card in enumerate(reset)}
    for t,eye in enumerate(row):
        head = positions[eye]
        if head>=k:
            return t
        for card,slot in positions.items():
            p = (slot+shift)%83
            positions[card] = 82+k-p if classes[head] and p>=k else p
    return len(row)


for name,case in cases.items():
    if case["status"]!="SAT":
        assert "key" not in case
        continue
    k,shift = map(int,name.split(","))
    key = case["key"]
    assert sorted(key[0])==list(range(83)) and len(key[1])==k and set(key[1])<={0,1}
    assert sha256(bytes(key[0]+key[1])).hexdigest()==case["key_hash"]
    observed = {n:read(r[1:],k,shift,key) for n,r in raw.items()}
    mirror = ([key[0][(k-1-i)%83] for i in range(83)],key[1][::-1])
    assert observed=={n:read(r[1:],k,83-shift,mirror) for n,r in raw.items()}
    assert observed==case["frozen"]["lengths"] and min(observed.values())>=26
print("Verified target inventory, key hashes, literal position replays and reflection.")
print("Cross-engine results:",Counter(c["status"] for c in saved["checks"].values()))
deep = json.loads((here/"deep_result.json").read_bytes())
for path,digest in deep["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
if deep["result"] and deep["result"]["status"]=="SAT":
    case = deep["result"]
    key = case["key"]
    assert sha256(bytes(key[0]+key[1])).hexdigest()==case["key_hash"]
    lengths = {n:read(row[1:],39,39,key) for n,row in raw.items()}
    assert lengths==case["frozen"]["lengths"] and min(lengths.values())>=40
    edges = {tuple(raw[n][1:i+1]) for n,length in lengths.items()
             for i in range(41,length+1)}
    assert (len(edges),sum(lengths.values())-360)==(case["frozen"]["distinct"],
                                                   case["frozen"]["total"])
    print("Forty-eye frozen continuation:",case["frozen"])
