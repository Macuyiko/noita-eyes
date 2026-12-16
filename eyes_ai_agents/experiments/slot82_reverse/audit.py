from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
long = json.loads((here/"long.json").read_bytes())
for record in (saved,long):
    for name,digest in record["hashes"].items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
plant = json.loads((root/"experiments/chaocipher_slot82_exact/result.json").read_bytes())["plant_row"]


def act(deck,right,read):
    index = right.index(read)
    left = deck[index:]+deck[:index]
    eye = left[0]
    left.insert(41,left.pop(1))
    right = right[index+1:]+right[:index+1]
    right.append(right.pop(2))
    return eye,left,right


for read in range(83):
    _,new,right = act(list(range(83)),list(range(83)),read)
    align = (81-read)%83
    assert right[81]==read
    new = new[align:]+new[:align]
    for position,token in enumerate(new):
        u = (position-read)%83
        before = 1 if u==43 else u-1 if 3<=u<=42 else (u-2)%83
        assert token==(read+before)%83


def verify(case,row,length):
    left,right = case["key"].copy(),list(range(83))
    allowed = set(case["active"])
    assert sorted(left)==list(range(83))
    assert all((p+d)%83 not in allowed for p in allowed for d in range(1,4))
    expected = row[-length:]
    for c,r in zip(expected,case["reads"]):
        actual,left,right = act(left,right,r)
        assert actual==c
    return len(allowed)


cases = [("plant",saved["results"]["plant"],plant,32),
         ("suffix",saved["results"]["suffix"],rows["W1"][1:],32),
         ("long",long["result"],rows["W1"][1:],long["length"])]
for name,case,row,length in cases:
    assert case["status"]=="SAT"
    print(name,"literal",length,"active",verify(case,row,length),"left",case["left_flank"])
print("PASS: all 6889 position inverses and three physical keys")
