from hashlib import sha256
import json
from pathlib import Path

import symbolic_tails as engine

HERE,ROOT = engine.HERE,engine.ROOT
original = engine.ties
CAP = 200_000


def backward(prefix,entry,classes):
    best = 0
    visits = 0
    roots = set()
    path = None

    def visit(deck,depth,choices):
        nonlocal visits,best,path
        if visits>=CAP:
            return
        visits += 1
        if depth>best:
            best,path = depth,choices
        if depth==len(prefix):
            roots.add(tuple(deck))
            return
        eye = prefix[-1-depth]
        for bit in (0,1):
            shifted = deck[:39]+deck[39:][::-1] if bit else deck
            prev = shifted[39:]+shifted[:39]
            head = prev.index(eye)
            if head<39 and classes[head]==bit:
                visit(prev,depth+1,choices+[(head,bit)])

    visit(entry,0,[])
    return dict(maximum=best,visits=visits,capped=visits>=CAP,
                choices=path,complete_roots=[list(r) for r in sorted(roots)])


source = ROOT/"data/corpus.json"
parent = HERE/"dense_propagated_result.json"
core_path = HERE/"tail_core_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
prefixes = [raw["W1"][1:40],raw["E2"][1:45]]
rows = [raw["W1"][40:],raw["E2"][45:]]
cores = json.loads(core_path.read_bytes())["results"]
results = {}
for name,record in json.loads(parent.read_bytes())["results"].items():
    gap = int(name)
    assert cores[name]["core"]==[16,21]
    inventory = sorted({tuple(w["bits"]) for w in record["case"]["wins"]})
    result = {}
    for dropped in ((16,),(21,),(16,21)):
        engine.ties = lambda g:[group for d,group in enumerate(original(g)) if d not in dropped]
        attempts = []
        for seed in inventory:
            case = engine.solve(rows,seed,gap)
            out = dict(seed=seed,status=case["status"],seconds=case["seconds"])
            if "key" in case:
                resets,classes = case["key"]
                mismatch = [i for i,group in enumerate(original(gap))
                            if len({case["heads"][p][t] for p,t in group})!=1]
                assert set(mismatch)<=set(dropped)
                inverse = [backward(prefix,entry,classes) for prefix,entry in zip(prefixes,resets)]
                shared = set(map(tuple,inverse[0]["complete_roots"]))&set(map(tuple,inverse[1]["complete_roots"]))
                case.update(mismatch=mismatch,backward=inverse,common_full_roots=len(shared))
                out["witness"] = case
            attempts.append(out)
            if "key" in case:
                break
        status = ("SAT" if "witness" in attempts[-1] else
                  "UNKNOWN" if any(x["status"]=="UNKNOWN" for x in attempts) else "UNSAT")
        result[",".join(map(str,dropped))] = dict(status=status,attempts=attempts)
        print(gap,dropped,status,
              [item["maximum"] for item in attempts[-1]["witness"]["backward"]]
              if status=="SAT" else len(attempts),flush=True)
    results[name] = result
paths = (source,parent,core_path,HERE/"symbolic_tails.py",HERE/"REPAIR_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"repair_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                  indent=2)+"\n")
