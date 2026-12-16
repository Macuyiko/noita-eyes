from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"full_tail_result.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
tails = [raw["W1"][40:],raw["E2"][45:]]
prior = json.loads((here/"dense_propagated_result.json").read_bytes())["results"]


def read(row,reset,classes):
    assert sorted(reset)==list(range(83))
    positions = [reset.index(eye) for eye in range(83)]
    heads = []
    bits = 0
    for i,eye in enumerate(row):
        h = positions[eye]
        if h>=39:
            break
        heads.append(h)
        bit = classes[h]
        bits |= bit<<i
        cut = [(p+39)%83 for p in positions]
        positions = [121-p if bit and p>=39 else p for p in cut]
    return heads,bits


for name,record in saved["results"].items():
    gap = int(name)
    seeds = {tuple(w["bits"]) for w in prior[name]["case"]["wins"]}
    complete = record["complete"]
    assert complete["lengths"]==[63,73]
    assert complete["counts"]["schedules"]==len(seeds)*(1<<17)
    for case in [complete]+record["levels"]:
        assert set(map(tuple,case["active_seeds"]))<=seeds
        assert (case["key"] is None)==(case["counts"].get("physical",0)==0)
        if case["key"] is None:
            continue
        witness = case["key"]
        resets,classes = witness["key"]
        assert sha256(bytes(sum(resets,[])+classes)).hexdigest()==witness["key_hash"]
        assert tuple(b&((1<<n)-1) for b,n in zip(witness["bits"],(58,61))) in seeds
        seq = [read(row,deck,classes) for row,deck in zip(tails,resets)]
        heads = [h for h,_ in seq]
        for h,(_,bits),n,want in zip(heads,seq,case["lengths"],witness["bits"]):
            assert len(h)>=n and bits&((1<<n)-1)==want
        for i in range(24):
            j = i+2*(i>=gap)
            assert heads[0][j]==heads[0][30+j]==heads[1][i]==heads[1][35+i]
        if "frozen_lengths" in witness:
            assert list(map(len,heads))==witness["frozen_lengths"]
    print("Verified",gap,complete["counts"],"deepest compatible",
          next((c["lengths"] for c in reversed(record["levels"]) if c["key"]),None)
          if not complete["key"] else complete["lengths"])
