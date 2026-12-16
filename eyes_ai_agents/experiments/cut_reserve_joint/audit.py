from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]


def length(row,k,shift,key):
    reset,classes = key
    assert sorted(reset)==list(range(83)) and set(classes)<={0,1} and len(classes)==k
    positions = {eye:slot for slot,eye in enumerate(reset)}
    for i,eye in enumerate(row):
        head = positions[eye]
        if head>=k:
            return i
        bit = classes[head]
        for card,pos in positions.items():
            moved = (pos+shift)%83
            positions[card] = 82+k-moved if bit and moved>=k else moved
    return len(row)


for plant in (saved["plant"]["prefix"],saved["breadth_plant"]):
    for row in saved["plant"]["prefix"]["plant_rows"]:
        assert length(row,5,27,plant["key"])==14
replayed = 0
for params, cases in saved["results"].items():
    k,shift = map(int,params.split(","))
    for name,case in cases.items():
        if case["status"]=="UNKNOWN":
            assert case["visits"]==1_000_000
        if case["key"] is None:
            continue
        counts = {n:length(row[1:],k,shift,case["key"]) for n,row in rows.items()}
        assert counts==case["frozen_lengths"]
        replayed += 1
print(f"PASS: two planted keys and {replayed} frozen target keys")
