from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.switched_symbol_classes.run import close,observations
from experiments.switched_slot_transport.run import fixture
from experiments.switch_decoder.run import roots_from

files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/toggle27_reset/result.json","experiments/toggle_digit_projection/result.json",
         "experiments/phase_rule_compare/PLAN.md","experiments/phase_rule_compare/run.py",
         "experiments/switched_symbol_classes/run.py","experiments/switched_slot_transport/run.py",
         "experiments/switch_decoder/run.py"]
corpus,policy,prior,projection = [json.loads((ROOT/p).read_bytes()) for p in files[:4]]
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
groups = next(p["groups"] for p in policy["policies"] if p["name"]=="full139")
class_of = {tuple(c):i for i,g in enumerate(groups) for c in g}
observed,_ = observations(rows,83,[],{})
states = {cell:i*83 for i,cell in enumerate((n,t) for n,row in rows.items() for t in range(len(row)+1))}
slot_a = len(states)*83
fixed = [[(observed(tuple(g[0])),observed(tuple(c))) for c in g[1:]] for g in groups]
reset = [(states[tuple(a)]+v,states[tuple(b)]+v) for a,b in prior["links"] for v in range(83)]

def phases(row):
    result = {"clock":[0],"mixed":[0],"27":[0]}
    for t,v in enumerate(row):
        result["clock"].append(1^result["clock"][-1])
        previous = row[t-1] if t else -1
        hit = t>0 and previous//5%5==1 and previous%5==3 and v//25==3
        result["mixed"].append(hit^result["mixed"][-1])
        result["27"].append((v==27)^result["27"][-1])
    return result

gates = {n:phases(row) for n,row in rows.items()}
assert phases([58,80,27])=={"clock":[0,1,0,1],"mixed":[0,0,1,1],"27":[0,0,0,1]}
assert [(n,t) for n,p in gates.items() for t,(a,b) in enumerate(zip(p["mixed"],p["mixed"][1:])) if a!=b]==[("E4",32)]
fixture()
assert close(rows,groups,83,[pair for g in fixed for pair in g]+reset,[])["status"]=="COLLISION"
report = []
for entry in prior["cases"]:
    cover,part = entry["cover"],entry["partition"]
    labels = {class_of["E4",t-1]:bit for t,bit in zip(cover,part,strict=True)}
    selected = [(tuple(c),bit) for i,bit in labels.items() for c in groups[i]]
    merged = [g for i,g in enumerate(groups) if i not in labels]
    fixed_heads = [observed(tuple(g[0])) for g in merged]
    merged.extend([c for i,b in labels.items() if b==bit for c in groups[i]] for bit in sorted(set(part)))
    common = [pair for i,g in enumerate(fixed) if i not in labels for pair in g]+reset
    anchor_sets = {}
    for gate in ("clock","mixed","27"):
        offset = gates["E4"][gate][cover[0]-1]
        anchor_sets[gate] = [(observed((n,t)),slot_a+(bit^gates[n][gate][t]^offset)) for (n,t),bit in selected]
    cases = {}
    for gate,anchors in anchor_sets.items():
        if gate=="27":
            result = entry["result"]
        else:
            result = close(rows,merged,83,common+anchors,[])
        status = result["status"]
        witness = None
        if status=="NO_COLLISION":
            root = roots_from(result["trace"],slot_a+2)
            fixed_roots = {root(x) for x in fixed_heads}
            if fixed_roots.intersection({root(slot_a),root(slot_a+1)}):
                status = "OVERLAP"
            else:
                offset = gates["E4"][gate][cover[0]-1]
                for n,row in rows.items():
                    for t,card in enumerate(row[:-1],1):
                        active = fixed_roots|{root(slot_a+(b^gates[n][gate][t]^offset)) for b in set(part)}
                        if root(states[n,t]+card) in active:
                            status = "FORCED_DOUBLE"
                            witness = [n,t+1,card]
                            break
                    if witness:
                        break
        cases[gate] = dict(status=status,witness=witness,result=result)
    matches = [list(pair) for pair in [("clock","mixed"),("clock","27"),("mixed","27")]
               if anchor_sets[pair[0]]==anchor_sets[pair[1]]]
    report.append(dict(cover=cover,partition=part,matches=matches,cases=cases))
    print(cover,part,{g:r["status"] for g,r in cases.items()},matches,flush=True)
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,cases=report))+"\n")
print({g:Counter(x["cases"][g]["status"] for x in report) for g in anchor_sets})
