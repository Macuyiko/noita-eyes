from hashlib import sha256
import json
from pathlib import Path

from symbolic_tails import HERE,ROOT,FIT,replay,solve

source = ROOT/"data/corpus.json"
seeds_file = HERE/"dense_propagated_result.json"
prior = HERE/"symbolic_tail_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
tails = [raw["W1"][40:],raw["E2"][45:]]
full = tuple(map(len,tails))
seeds = {int(name):sorted(tuple(w["bits"]) for w in v["case"]["wins"])
         for name,v in json.loads(seeds_file.read_bytes())["results"].items()}
results = {}
for gap,inventory in seeds.items():
    memo = {}

    def check(lengths,aligned=True):
        signature = (lengths,aligned)
        if signature in memo:
            return memo[signature]
        rows = [row[:n] for row,n in zip(tails,lengths)]
        tried = []
        for seed in inventory:
            case = solve(rows,seed,gap if aligned else None)
            item = dict(seed=seed,status=case["status"],seconds=case["seconds"])
            if "key" in case:
                decks,classes = case["key"]
                case["frozen_lengths"] = [len(replay(row,deck,classes)[0])
                                          for row,deck in zip(tails,decks)]
                item["witness"] = case
            tried.append(item)
            if "key" in case:
                break
        verdict = ("SAT" if "witness" in tried[-1] else
                   "UNKNOWN" if any(t["status"]=="UNKNOWN" for t in tried) else "UNSAT")
        out = dict(lengths=lengths,aligned=aligned,status=verdict,tried=tried)
        memo[signature] = out
        print(gap,lengths,aligned,verdict,flush=True)
        return out

    def boundary(trajectory):
        if check(trajectory(0))["status"]!="SAT":
            return None
        lo,hi = 0,max(b-a for a,b in zip(FIT,full))
        if check(trajectory(hi))["status"]!="UNSAT":
            return None
        while hi-lo>1:
            mid = (lo+hi)//2
            state = check(trajectory(mid))["status"]
            if state=="UNKNOWN":
                return None
            if state=="SAT":
                lo = mid
            else:
                hi = mid
        return dict(last=trajectory(lo),next=trajectory(hi))

    variants = {
        "balanced":lambda d:tuple(min(n+d,last) for n,last in zip(FIT,full)),
        "full_W1":lambda d:(full[0],min(FIT[1]+d,full[1])),
        "full_E2":lambda d:(min(FIT[0]+d,full[0]),full[1]),
    }
    bounds = {name:boundary(fn) for name,fn in variants.items()}
    check(full,aligned=False)
    results[gap] = dict(bounds=bounds,cases=list(memo.values()))
paths = (source,seeds_file,prior,HERE/"symbolic_tails.py",HERE/"TAIL_BOUNDARY_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"tail_boundary_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                         indent=2)+"\n")
