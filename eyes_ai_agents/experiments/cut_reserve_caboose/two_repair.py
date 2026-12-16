from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import common_reset as exact
import unrestricted_bridge as relaxed
from symbolic_tails import ties

HERE,ROOT = exact.HERE,exact.ROOT
source = ROOT/"data/corpus.json"
prior = HERE/"dense_propagated_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
projection_rows = [raw["W1"][25:98],raw["E2"][25:106]]
tails = [raw["W1"][25:],raw["E2"][25:]]
STARTS = (15,20)
policies = list(product((4,6),(16,21)))


def select(gap,dropped,shift=(0,0)):
    return [tuple((p,t+shift[p]) for p,t in group) for i,group in enumerate(ties(gap))
            if i not in dropped]


def backward(prefix,entry,classes):
    decks = {tuple(entry)}
    for t,eye in enumerate(reversed(prefix)):
        previous = set()
        for deck in decks:
            for bit in (0,1):
                cut = deck[:39]+deck[39:][::-1] if bit else deck
                before = cut[39:]+cut[:39]
                h = before.index(eye)
                if h<39 and classes[h]==bit:
                    previous.add(before)
        if not previous:
            return t
        decks = previous
    return len(prefix)


fixture,seed,bridge,digest = relaxed.fixture()
known = [(a<<n)|b for a,b,n in zip(seed,bridge,STARTS)]
exact.ties = lambda g:select(g,(4,16),STARTS)
control = exact.solve(fixture,known,11,-1,(),(0,0),tuple(map(len,fixture)))
assert "key" in control
positive = relaxed.solve(fixture,seed,known=bridge,offsets=(0,1,2,3,5,6))
assert "bridge" in positive
print("Controls passed",flush=True)

inventory = json.loads(prior.read_bytes())["results"]
seeds = {int(gap):sorted({tuple(w["bits"]) for w in item["case"]["wins"]})
         for gap,item in inventory.items()}
projections = {}
for early in (4,6):
    cases = {}
    normalized = {tuple(b&((1<<n)-1) for b,n in zip(seed,(57,60)))
                  for variants in seeds.values() for seed in variants}
    for seed in sorted(normalized):
        case = relaxed.solve(projection_rows,seed,offsets=[d for d in range(7) if d!=early])
        cases[str(seed)] = case
    projections[early] = cases
    print("early drop",early,dict(Counter(c["status"] for c in cases.values())),flush=True)

results = {}
for gap,variants in seeds.items():
    cases = {}
    for early,late in policies:
        exact.ties = lambda g:select(g,(early,late))
        trials = []
        skipped = Counter()
        for seed in variants:
            observable = tuple(b&((1<<n)-1) for b,n in zip(seed,(57,60)))
            projection = projections[early][str(observable)]
            if "bridge" not in projection:
                skipped[projection["status"]] += 1
                continue
            case = exact.solve(tails,seed,gap,-1,(),STARTS)
            if "key" in case:
                deck,classes = case["key"]
                h = case["heads"]
                assert all(len({h[p][STARTS[p]+t] for p,t in group})==1
                           for group in select(gap,(early,late)))
                case["frozen_backward"] = backward(raw["W1"][1:25],deck,classes)
            trials.append(dict(seed=seed,case=case))
            if "key" in case:
                break
        cases[f"{early},{late}"] = dict(trials=trials,skipped=skipped)
        print(gap,early,late,dict(skipped),dict(Counter(t["case"]["status"] for t in trials)),flush=True)
    results[gap] = cases
paths = (source,prior,HERE/"TWO_REPAIR_PLAN.md",HERE/"common_reset.py",
         HERE/"unrestricted_bridge.py",HERE/"symbolic_tails.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"two_repair_result.json").write_text(json.dumps(dict(control=control,positive=positive,
    plant_hash=digest,projections=projections,results=results,hashes=hashes),indent=2)+"\n")
