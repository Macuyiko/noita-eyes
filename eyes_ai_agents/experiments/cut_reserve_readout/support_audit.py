from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"support_result.json").read_bytes())
for path,digest in result["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
assert result["controls"]["sibling_negative"]["status"]=="UNSAT"
target = result["target"]
if target is None:
    assert result["controls"]["plant"]["status"]=="UNKNOWN"
elif target["status"]=="SAT":
    key = target["key"]
    assert sha256(bytes(key[0]+key[1])).hexdigest()==target["key_hash"]
    raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
    covered = set()
    for name,row in raw.items():
        heads = target["frozen"]["decoded"][name]
        deck,classes = key[0].copy(),key[1]
        for i,head in enumerate(heads,1):
            assert head<39 and deck[head]==row[i]
            if i<=40:
                covered.add(head)
            for _ in range(39):
                deck.insert(0,deck.pop())
            if classes[head]:
                deck[39:] = deck[39:][::-1]
        if len(heads)<len(row)-1:
            assert deck.index(row[len(heads)+1])>=39
    assert len(covered)==target["support"]<=30
    total = sum(map(len,target["frozen"]["decoded"].values()))-360
    assert total==target["frozen"]["total"]
print("PASS: support-test provenance and available target witness")
short = json.loads((here/"short_result.json").read_bytes())
for path,digest in short["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
case = short["target"]
if case and "key" in case:
    raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
    key = case["key"]
    assert sha256(bytes(key[0]+key[1])).hexdigest()==case["key_hash"]
    decoded = case["frozen"]["decoded"]
    known = {h for row in decoded.values() for h in row[:26]}
    assert len(known)==case["support"]
    restricted = set()
    edges = set()
    for name,row in decoded.items():
        deck = key[0].copy()
        kept = True
        for i,h in enumerate(row,1):
            assert h<39 and deck[h]==raw[name][i]
            if i>26:
                prefix = tuple(raw[name][1:i+1])
                edges.add(prefix)
                kept = kept and h in known
                if kept:
                    restricted.add(prefix)
            for _ in range(39):
                deck.insert(0,deck.pop())
            if key[1][h]:
                deck[39:] = deck[39:][::-1]
        if len(row)<len(raw[name])-1:
            assert deck.index(raw[name][len(row)+1])>=39
    assert len(edges)==case["frozen"]["distinct"]
    assert len({h for row in decoded.values() for h in row})==case["frozen"]["support"]
    print("Verified shorter key; distinct continuation:",len(edges))
    print("Distinct continuation if no new slots are admitted:",len(restricted))
