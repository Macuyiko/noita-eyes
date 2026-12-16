from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
forks = json.loads((here/"result.json").read_bytes())
prefix = json.loads((here/"prefix.json").read_bytes())
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
for saved in (forks,prefix):
    for name,digest in saved["hashes"].items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest


def decode(row,key,active):
    left,right = key.copy(),list(range(83))
    out = []
    for eye in row:
        choice = next((j for j,p in enumerate(right) if p in active and left[j]==eye),None)
        if choice is None:
            return out
        out.append(right[choice])
        left = left[choice:]+left[:choice]
        moved = left.pop(1)
        left = left[:41]+[moved]+left[41:]
        right = right[choice+1:]+right[:choice+1]
        moved = right.pop(2)
        right = right+[moved]
    return out


def check(case,views,lengths):
    active = set(case["active"])
    key = case["key"]
    assert sorted(key)==list(range(83))
    assert all((r+d)%83 not in active for r in active for d in (1,2,3))
    full = [decode(row,key,active) for row in views]
    assert [seq[:size] for seq,size in zip(full,lengths)]==case["codes"]
    return [len(x) for x in full]


assert check(forks["control"],forks["control_rows"],[16]*3)==[16]*3
for name,case in forks["results"].items():
    if name=="full":
        continue
    matches = check(case,[rows[n][case["start"]:] for n in case["names"]],
                    [16]*len(case["names"]))
    assert matches==list(case["frozen_matches"].values())
fit = prefix["result"]
matches = check(fit,[r[1:] for r in rows.values()],[18]*9)
assert matches==list(fit["frozen_matches"].values())
print("PASS: all six keys, shared prefix sites",len(fit["active"]),"frozen extensions",
      [x-18 for x in matches])
