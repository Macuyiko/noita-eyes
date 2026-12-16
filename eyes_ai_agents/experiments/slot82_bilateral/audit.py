from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"window.json").read_bytes())
for file,digest in saved["hashes"].items():
    assert sha256((root/file).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
lo,hi = saved["raw_window"]
left = saved["key"].copy()
right = list(range(83))
active = set(saved["active"])
assert sorted(left)==list(range(83))
assert all((r+d)%83 not in active for r in active for d in (1,2,3))
for eye,r in zip(rows["W1"][lo:hi],saved["reads"]):
    at = right.index(r)
    assert left[at]==eye
    left = left[at:]+left[:at]
    left.insert(41,left.pop(1))
    right = right[at+1:]+right[:at+1]
    right.append(right.pop(2))
assert hi-lo==len(saved["reads"])==89
hits = {}
for gap in (11,12):
    pairs = [(40+d+2*(d>=gap),70+d+2*(d>=gap)) for d in range(1,24)]
    hits[gap] = sum(saved["reads"][a-lo]==saved["reads"][b-lo] for a,b in pairs)
(here/"audit.json").write_text(json.dumps(dict(replayed=89,tie_hits=hits),indent=2)+"\n")
print("PASS 89 literal replay, optional unused tie scores",hits)
