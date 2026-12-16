from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
report = json.loads((HERE/"result.json").read_bytes())
for path,digest in report["hashes"].items():
    assert sha256((ROOT/path).read_bytes()).hexdigest()==digest
rows = {n:r[1:] for n,r in json.loads((ROOT/"data/corpus.json").read_bytes())["full"].items()}
parent = ROOT/"experiments/cut_reserve_inventory/result.json"
expected = {p for p,c in json.loads(parent.read_bytes())["results"].items() if "key" in c}
results = report["results"]
assert len(expected)==260 and expected==results.keys()
assert Counter(c["status"] for c in results.values())==report["counts"]


def decode(rows,k,shift,key):
    reset,classes = key
    assert sorted(reset)==list(range(83)) and len(classes)==k and set(classes)<={0,1}
    origin = {eye:slot for slot,eye in enumerate(reset)}
    lengths = {}
    for name,row in rows.items():
        position = origin.copy()
        for i,eye in enumerate(row):
            head = position[eye]
            if head>=k:
                lengths[name] = i
                break
            for card,slot in position.items():
                p = (slot+shift)%83
                position[card] = 82+k-p if classes[head] and p>=k else p
        else:
            lengths[name] = len(row)
    return lengths


best = None
verified = 0
for params,case in results.items():
    if "key" not in case:
        assert case["status"] in ("UNKNOWN","INFEASIBLE")
        continue
    k,shift = map(int,params.split(","))
    key = case["key"]
    assert sha256(bytes(key[0]+key[1])).hexdigest()==case["key_hash"]
    lengths = decode(rows,k,shift,key)
    reflected = ([key[0][(k-1-i)%83] for i in range(83)],key[1][::-1])
    assert lengths==decode(rows,k,83-shift,reflected)==case["frozen"]["lengths"]
    assert min(lengths.values())>=26
    edges = {tuple(rows[name][:i]) for name,length in lengths.items() for i in range(27,length+1)}
    total = sum(lengths.values())-26*len(rows)
    assert (len(edges),total)==(case["frozen"]["distinct"],case["frozen"]["total"])
    value = (len(edges),total,params)
    best = value if best is None else max(best,value)
    verified += 1
print("Verified keys and mirrors:",verified)
print("Best distinct / total / settings:",best)
