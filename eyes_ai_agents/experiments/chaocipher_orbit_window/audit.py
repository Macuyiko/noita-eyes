from hashlib import sha256
import json
from pathlib import Path
from random import Random

here = Path(__file__).resolve().parent
root = here.parents[1]
receipt = json.loads((here/"coverage.json").read_bytes())
for name,digest in receipt["hashes"].items():
    assert sha256((root/name).read_bytes()).hexdigest()==digest
rng = Random(544)
result = {}
for slot,rows in receipt["results"].items():
    for case in rows:
        active = case["active"]
        assert case["fixed"]
        # Right removal and insertion slide the relative indices
        # 2..slot, which contain no active label for these sets.
        for r in active:
            assert all((p-r-1)%83 not in range(2,int(slot)+1) for p in active)
        maps = []
        for r in active:
            after = list(range(83))
            for d in range(1,41):
                after[(r+d)%83]=(r+d+1)%83
            after[(r+41)%83]=(r+1)%83
            maps.append(after)
        reach = set(active)
        while True:
            before = reach|{m[p] for m in maps for p in reach}
            if before==reach:
                break
            reach=before
        absent = sorted(set(range(83))-reach)
        assert set(case["unseen"])<=set(absent)
        deck = list(range(83))
        for _ in range(150):
            i = rng.randrange(len(active))
            r = active[i]
            assert deck[r] in reach
            deck = [deck[p] for p in maps[i]]
        result[f"{slot}:{','.join(map(str,active))}"] = absent
for slot,active in receipt["remaining"]:
    assert result[f"{slot}:{','.join(map(str,active))}"]
(here/"coverage_audit.json").write_text(json.dumps(result,indent=2)+"\n")
print("PASS: position closure for all",len(result),"quadruples;",
      sum(bool(x) for x in result.values()),"have unread cards")
