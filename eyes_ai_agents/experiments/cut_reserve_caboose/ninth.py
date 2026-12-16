from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import unrestricted_bridge as projection
import common_reset as full
from symbolic_tails import ties

HERE,ROOT = projection.HERE,projection.ROOT
source = ROOT/"data/corpus.json"
parent = HERE/"dense_propagated_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = [raw["W1"][25:98],raw["E2"][25:106]]
suffixes = [raw["W1"][25:],raw["E2"][25:]]


def expand(records,gap):
    occupied = {cell for group in ties(gap) for cell in group}
    result = {}
    for win in records:
        original = win["bits"]
        for p,end in enumerate((55,58)):
            for t in range(end):
                if (p,t) in occupied or original[p]>>t&1:
                    continue
                complete = original.copy()
                complete[p] |= 1<<t
                observable = tuple(b&((1<<n)-1) for b,n in zip(complete,(57,60)))
                result.setdefault(observable,set()).add(tuple(complete))
    return result


def within(rows,seed,gap):
    domains,frames = zip(*(projection.slot_paths(r,w,b)
                          for r,w,b in zip(rows,seed,projection.START)))
    if any(not v for table in domains for v in table.values()):
        return "card_domain"
    for group in ties(gap):
        common = set(range(39))
        for p,t in group:
            eye = rows[p][projection.START[p]+t]
            common.intersection_update(h for h,s in enumerate(frames[p][t]) if s in domains[p][eye])
        if not common:
            return "head_domain"
    return None


def backwards(row,deck,classes):
    active = {tuple(deck)}
    for d,eye in enumerate(reversed(row)):
        next_state = set()
        for state in active:
            for bit in (0,1):
                cut = state[:39]+state[39:][::-1] if bit else state
                prev = cut[39:]+cut[:39]
                h = prev.index(eye)
                if h<39 and classes[h]==bit:
                    next_state.add(prev)
        if not next_state:
            return d
        active = next_state
    return len(row)


fixture,seed,bridge,plant_hash = projection.fixture()
control = projection.solve(fixture,seed)
assert "bridge" in control
assert within(fixture,seed,11) is None
paths = (source,parent,HERE/"NINTH_PLAN.md",HERE/"unrestricted_bridge.py",
         HERE/"common_reset.py",HERE/"symbolic_tails.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
results = {}
for gap,record in json.loads(parent.read_bytes())["results"].items():
    gap = int(gap)
    candidates = expand(record["case"]["wins"],gap)
    counts = Counter()
    survivors = []
    cases = {}
    for seed,variants in sorted(candidates.items()):
        reason = within(rows,seed,gap)
        if reason:
            counts[reason] += 1
            continue
        case = projection.solve(rows,seed)
        counts[case["status"]] += 1
        cases[str(seed)] = case
        if "bridge" in case:
            survivors.append((seed,variants))
    assert sum(counts.values())==len(candidates)
    exact = []
    for seed,variants in survivors[:4]:
        for variant in sorted(variants):
            case = full.solve(suffixes,variant,gap,-1,(),projection.START)
            if "key" in case:
                deck,classes = case["key"]
                case["frozen_shared_prefix"] = backwards(raw["W1"][1:25],deck,classes)
            exact.append(dict(seed=variant,case=case))
            if "key" in case:
                break
        if "key" in exact[-1]["case"]:
            break
    results[gap] = dict(counts=counts,cases=cases,exact=exact)
    print(gap,dict(counts),"exact",[c["case"]["status"] for c in exact],flush=True)
    (HERE/"ninth_result.json").write_text(json.dumps(dict(results=results,control=control,
        plant_hash=plant_hash,hashes=hashes),indent=2)+"\n")
