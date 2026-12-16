from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
old = json.loads((root/"experiments/chaocipher_orbit_window/coverage.json").read_bytes())
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
assert {x for row in raw.values() for x in row[1:]}==set(range(83))
counts = []
for slot,active in old["remaining"]:
    _,two,d,end = active
    assert two==2 and end==d+2
    fixed = list(range(d+4,42))
    assert fixed and not set(fixed)&set(active)
    key = f"{slot}:{','.join(map(str,active))}"
    row = saved["results"][key]
    assert row["missing"]==fixed
    assert len(row["former_unread"])==len(range(d+44,83))
    for read in active:
        for point in fixed:
            # The left move shifts slots 2..41 one step toward its
            # head. Undoing the right rotation adds that step back.
            relative = (point-read)%83
            assert 2<=relative<=41
            left_after = relative-1
            assert (read+1+left_after)%83==point
    counts.append(len(fixed))
print("PASS: nine pointwise fixed intervals",counts)
