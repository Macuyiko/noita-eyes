from hashlib import sha256
import json
from pathlib import Path

from common_reset import HERE,ROOT,START,N,common_length,plant,solve


def frozen_prefix(row,entry,classes):
    active = {tuple(entry)}
    for depth,eye in enumerate(reversed(row)):
        predecessors = set()
        for deck in active:
            for bit in (0,1):
                unflip = deck[:39]+deck[39:][::-1] if bit else deck
                previous = unflip[39:]+unflip[:39]
                head = previous.index(eye)
                if head<39 and classes[head]==bit:
                    predecessors.add(previous)
        if not predecessors:
            return depth
        active = predecessors
    return len(row)


fixture,bits,digest = plant()
common = common_length(fixture)
assert common==24
starts = tuple(t-common for t in START)
controls = {}
for name,rows in (("original",fixture),("renamed",[[(17*x+5)%N for x in r] for r in fixture])):
    case = solve([r[common:] for r in rows],bits,11,16,((1,2,3),),starts)
    assert case["status"]!="INFEASIBLE"
    controls[name] = case
    print("Plant fork",name,case["status"],flush=True)
source = ROOT/"data/corpus.json"
prior = HERE/"copy_repair_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
results = {}
if any("key" in c for c in controls.values()):
    rows = [raw[n][1:] for n in ("W1","E2")]
    assert common_length(rows)==common
    for gap,records in json.loads(prior.read_bytes())["results"].items():
        for record in records:
            if record["status"]!="SAT" or len(record["blocks"])!=1:
                continue
            seed = record["tried"][-1]["seed"]
            case = solve([r[common:] for r in rows],seed,int(gap),record["offset"],
                         record["blocks"],starts)
            if "key" in case:
                deck,classes = case["key"]
                case["frozen_shared_prefix"] = frozen_prefix(rows[0][:common],deck,classes)
            label = f"{gap},{record['offset']},{record['blocks'][0]}"
            results[label] = case
            print(label,case["status"],flush=True)
paths = (source,prior,HERE/"common_reset.py",HERE/"symbolic_tails.py",HERE/"FORK_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"fork_result.json").write_text(json.dumps(dict(results=results,controls=controls,
    common=common,plant_hash=digest,hashes=hashes),indent=2)+"\n")
