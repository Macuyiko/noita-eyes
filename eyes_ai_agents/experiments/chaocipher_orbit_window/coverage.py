from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
previous = root/"experiments/chaocipher_near_slots"
source = root/"data/corpus.json"
panels = json.loads(source.read_bytes())["full"]
assert sum(map(len,panels.values()))==1036
used = {x for row in panels.values() for x in row[1:]}
assert used==set(range(83))
safe = json.loads((previous/"result.json").read_bytes())["results"]
status = json.loads((previous/"full.json").read_bytes())["results"]
data = {}
for slot,item in safe.items():
    n = int(slot)
    rows = []
    for c in item["cases"]:
        active = c["right"]
        if len(active)!=4:
            continue
        fixed = True
        touched = set(active)
        for r in active:
            relative = [(r+i+1)%83 for i in range(83)]
            updated = relative.copy()
            updated.insert(n,updated.pop(2))
            # A fixed position of each active label is stronger than
            # equality of the occupied sets.
            fixed &= all((a==b or a not in active) for a,b in zip(relative,updated))
            left = [(r+i)%83 for i in range(83)]
            rearranged = left.copy()
            rearranged.insert(41,rearranged.pop(1))
            touched.update(a for a,b in zip(left,rearranged) if a!=b)
        unseen = sorted(set(range(83))-touched) if fixed else []
        rows.append(dict(active=active,fixed=fixed,unseen=unseen))
    data[slot] = rows
    print(slot,len(rows),sum(bool(x["unseen"]) for x in rows),flush=True)
lookup = {(slot,tuple(x["active"])):x for slot,rows in data.items() for x in rows}
remaining = [(slot,tuple(x["right"])) for slot,rows in status.items()
             for x in rows if x["status"]=="UNKNOWN"]
assert len(remaining)==9
assert all(lookup[x]["unseen"] for x in remaining)
for key in remaining:
    print(key,"invisible",lookup[key]["unseen"])
paths = (source,previous/"result.json",previous/"full.json",here/"COVERAGE_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"coverage.json").write_text(json.dumps(dict(results=data,remaining=remaining,hashes=hashes),indent=2)+"\n")
