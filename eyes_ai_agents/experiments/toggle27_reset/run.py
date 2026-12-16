from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switched_symbol_classes.run import close, observations
from experiments.switch_decoder.run import roots_from

files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
         "experiments/emitted_toggle/transport.json", "experiments/previous_eye_gate/result.json",
         "experiments/toggle27_reset/PLAN.md", "experiments/toggle27_reset/run.py",
         "experiments/switched_symbol_classes/run.py", "experiments/switch_decoder/run.py"]
corpus, policy, prior, old = [json.loads((ROOT / p).read_bytes()) for p in files[:4]]
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len, rows.values())) == 1027
groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
class_of = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
observed, _ = observations(rows, 83, [], {})
states = {(n,t): i * 83 for i,(n,t) in enumerate(
    (n,t) for n,row in rows.items() for t in range(len(row)+1))}
slot_a = len(states)*83
fixed = [[(observed(tuple(g[0])),observed(tuple(c))) for c in g[1:]] for g in groups]

def prefix_pairs(rows):
    buckets = defaultdict(list)
    for n,row in rows.items():
        for t in range(len(row)+1):
            buckets[tuple(row[:t])].append((n,t))
    return [(b[0],c) for b in buckets.values() for c in b[1:]]

assert prefix_pairs({"A":[1,2],"B":[1,3],"C":[2,1]}) == [
    (("A",0),("B",0)),(("A",0),("C",0)),(("A",1),("B",1))]
links = prefix_pairs(rows)
reset = [(states[a]+v,states[b]+v) for a,b in links for v in range(83)]
cases = []
for entry in prior["cases"]:
    assert entry["result"]["status"] == "NO_COLLISION"
    cover, part = entry["cover"], entry["partition"]
    labels = {class_of["E4",t-1]: bit for t,bit in zip(cover,part,strict=True)}
    selected = [(tuple(c),bit) for i,bit in labels.items() for c in groups[i]]
    def phase(n,t):
        return rows[n][:t].count(27)%2
    def equivalent(candidate):
        if candidate["cover"] != cover or candidate["partition"] != part:
            return False
        def gate(n,t):
            return candidate["mask"] >> (rows[n][t-1]//candidate["place"]%5) & 1
        offset = gate("E4",cover[0]-1)
        return all((gate(*c)^offset) == phase(*c) for c,_ in selected)
    matches = sum(equivalent(c) for c in old["cases"])
    anchors = [pair for i,g in enumerate(fixed) if i not in labels for pair in g]
    anchors.extend((observed(c),slot_a+(bit^phase(*c))) for c,bit in selected)
    merged = [g for i,g in enumerate(groups) if i not in labels]
    fixed_heads = [observed(tuple(g[0])) for g in merged]
    merged.extend([c for i,b in labels.items() if b==bit for c in groups[i]]
                  for bit in sorted(set(part)))
    result = close(rows,merged,83,anchors+reset,[])
    witness = None
    status = result["status"]
    if status == "NO_COLLISION":
        root = roots_from(result["trace"],slot_a+2)
        fixed_roots = {root(x) for x in fixed_heads}
        for n,row in rows.items():
            for t,card in enumerate(row[:-1],1):
                active = fixed_roots | {root(slot_a+(b^phase(n,t))) for b in set(part)}
                if root(states[n,t]+card) in active:
                    witness = [n,t+1,card]
                    status = "FORCED_DOUBLE"
                    break
            if witness:
                break
    cases.append(dict(cover=cover,partition=part,matches=matches,status=status,witness=witness,result=result))
    print(cover,part,status,matches,witness,flush=True)
hashes = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,links=links,cases=cases))+"\n")
print(len(links),Counter(c["status"] for c in cases))
