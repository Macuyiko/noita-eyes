from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
records = [json.loads((here/file).read_bytes()) for file in
           ("result.json","joint_result.json","comparison.json")]
for record in records:
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest
local,joint,comparison = records
assert set(local["results"])==set(joint["results"])==set(comparison["results"])
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
for name,case in local["results"].items():
    k,shift = map(int,name.split(","))
    classes = case["surviving"]
    assert classes==sorted(set(classes))
    assert all(0<m<(1<<k)-1 for m in classes)
    counts = [item["remaining"] for item in case["trail"]]
    assert len(counts)==30 and counts==sorted(counts,reverse=True)
    assert counts[-1]==len(classes)
    for item in case["trail"]:
        panel,start,stop = item["raw"]
        assert start>=1 and stop-start==18 and len(set(raw[panel][start:stop]))<=14
assert joint["oracle_checks"]==366
print("Exact class-domain counts and hashed scope verified.")
print("Restricted:",Counter(c["status"] for c in joint["results"].values()))
print("Unrestricted:",Counter(c["status"] for c in comparison["results"].values()))
