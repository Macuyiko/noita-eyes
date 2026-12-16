from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
data = json.loads((here/"dense_propagated_result.json").read_bytes())
for path,digest in data["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
tails = [raw["W1"][40:],raw["E2"][45:]]
original = (56,59)
poly = [1]+[0]*8
for weight in [1]*19+[2]+[4]*23:
    for j in range(8,weight-1,-1):
        poly[j] += poly[j-weight]


def replay(row,reset,classes,expected):
    positions = {card:slot for slot,card in enumerate(reset)}
    moves = 0
    heads = []
    for t,eye in enumerate(row):
        h = positions[eye]
        if h>=39:
            break
        heads.append(h)
        flip = classes[h]
        moves |= flip<<t
        for card,slot in positions.items():
            p = (slot+39)%83
            positions[card] = 121-p if flip and p>=39 else p
    assert moves&((1<<expected[0])-1)==expected[1]
    return heads


solutions = {}
for gap,record in data["results"].items():
    gap = int(gap)
    case = record["case"]
    counts = case["counts"]
    assert len(case["wins"])==sum(c.get("physical",0) for c in counts.values())
    for n,c in counts.items():
        assert c["base"]==poly[int(n)]
        pruned = c.get("base_cards",0)+c.get("base_heads",0)
        assert 16*(c["windows"]-pruned)==sum(c.get(k,0) for k in ("cards","heads","exact"))
    seen = set()
    for win in case["wins"]:
        key = win["key"]
        resets,classes = key
        assert all(sorted(row)==list(range(83)) for row in resets)
        assert set(classes)<={0,1} and len(classes)==39
        assert sha256(bytes(sum(resets,[])+classes)).hexdigest()==win["key_hash"]
        bits = tuple(win["bits"])
        assert bits not in seen
        seen.add(bits)
        assert win["count"]==sum((mask&((1<<(n-1))-1)).bit_count()
                                 for n,mask in zip(original,bits))
        heads = [replay(row,reset,classes,(n+2,mask))
                 for row,reset,n,mask in zip(tails,resets,original,bits)]
        assert list(map(len,heads))==win["frozen_lengths"]
        assert all(len(h)>=n+2 for h,n in zip(heads,original))
        for i in range(24):
            j = i+2*(i>=gap)
            assert heads[0][j]==heads[0][30+j]==heads[1][i]==heads[1][35+i]
    print("Gap",gap,"verified schedules",len(seen))
    assert counts["7"].get("physical",0)==0
    assert max(sum(w["frozen_lengths"])-119 for w in case["wins"])==7
    solutions[gap] = seen
assert len(solutions[11])==42 and len(solutions[12])==16
assert solutions[12]<solutions[11]
alternate = json.loads((here/"seven_11.json").read_bytes())
assert not alternate["wins"]
assert alternate["counts"]["7"]==data["results"]["11"]["case"]["counts"]["7"]
print("PASS: schedule subset and independent seven-reversal gap-11 verdict")
