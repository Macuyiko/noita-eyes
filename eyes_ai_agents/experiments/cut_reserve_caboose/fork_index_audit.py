from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
new = json.loads((here/"fork_index_result.json").read_bytes())
old = json.loads((here/"fork_all_seed_result.json").read_bytes())
for path,digest in new["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
assert len(new["results"])==12 and new["results"].keys()==old["results"].keys()
for seed,case in new["results"].items():
    assert case["3"]["shared"]==old["results"][seed]["shared"]
    assert case["3"]["eliminated"]==old["results"][seed]["eliminated"]
    for cap,part in case.items():
        assert part["shared"]==sum(part["eliminated"].values())+len(part["survivors"])
        assert all(0<=int(x)<7 for x in part["eliminated"])
        assert all(max(pair[2:])<=int(cap) for pair in part["survivors"])
for cap in ("3","4","5"):
    parts = [case[cap] for case in new["results"].values()]
    print(cap,"shared range",min(p["shared"] for p in parts),max(p["shared"] for p in parts),
          "survivors",sum(len(p["survivors"]) for p in parts))
print("PASS: exact seed inventory, literal cap-three cross-check, and screen counts")
