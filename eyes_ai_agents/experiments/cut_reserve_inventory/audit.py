from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
record = json.loads((HERE/"result.json").read_bytes())
for path,digest in record["hashes"].items():
    assert sha256((ROOT/path).read_bytes()).hexdigest()==digest


def read(rows,k,s,key):
    reset,classes = key
    assert sorted(reset)==list(range(83)) and len(classes)==k and set(classes)<={0,1}
    initial = [reset.index(card) for card in range(83)]
    lengths = {}
    for name,row in rows.items():
        position = initial.copy()
        lengths[name] = len(row)
        for i,card in enumerate(row):
            head = position[card]
            if head>=k:
                lengths[name] = i
                break
            cut = [(p+s)%83 for p in position]
            position = [82+k-p if classes[head] and p>=k else p for p in cut]
    return lengths


raw = json.loads((ROOT/"data/corpus.json").read_bytes())["full"]
rows = {n:r[1:] for n,r in raw.items()}
local = json.loads((ROOT/"experiments/cut_reserve_motifs/long_result.json").read_bytes())
expected = set()
for params,(status,_) in local["results"]["1"]["outcomes"].items():
    k,s = map(int,params.split(","))
    if s<42 and status=="SAT" and params not in record["calibration"]:
        expected.add(params)
assert set(record["results"])==expected
assert Counter(c["status"] for c in record["results"].values())==record["counts"]
best = None
best_total = 0
replays = 0
for params,case in record["results"].items():
    if "key" not in case:
        assert case["status"] in ("INFEASIBLE","UNKNOWN")
        continue
    k,s = map(int,params.split(","))
    key = case["key"]
    assert sha256(bytes(key[0]+key[1])).hexdigest()==case["key_hash"]
    lengths = read(rows,k,s,key)
    reflected = ([key[0][(k-1-i)%83] for i in range(83)],key[1][::-1])
    assert lengths==read(rows,k,83-s,reflected)==case["frozen_lengths"]
    assert min(lengths.values())>=14
    replays += 1
    total = sum(lengths.values())-14*len(rows)
    if best is None or total>best_total:
        best,best_total = params,total
print("Independent replays including reflection:",replays)
print("Best total continuation:",best,best_total)
extra = {tuple(raw[name][1:i+1])
         for name,length in record["results"][best]["frozen_lengths"].items()
         for i in range(15,length+1)}
assert len(extra)==11
completion = json.loads((HERE/"completion_result.json").read_bytes())
for path,digest in completion["hashes"].items():
    assert sha256((ROOT/path).read_bytes()).hexdigest()==digest
assert len(completion["maxima"])==128
assert completion["observed"]==best_total
assert Counter(completion["maxima"])=={int(n):c for n,c in completion["counts"].items()}
print("Distinct continuation edges:",len(extra))
print("Completion control maxima at least as long:",sum(n>=best_total for n in completion["maxima"]))
