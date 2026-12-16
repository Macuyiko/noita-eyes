from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from local import HERE, ROOT, N, K, SHIFT, plant, solve


def state_trace(row,heads,classes):
    deck = list(range(N))
    entries = []
    for h in heads:
        entries.append(deck[h])
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if classes[h]:
            deck[K:] = deck[K:][::-1]
    invalid = [(i,j,row[i]==row[j]) for i,j in combinations(range(len(row)),2)
               if (entries[i]==entries[j])!=(row[i]==row[j])]
    if invalid:
        return invalid,None
    known = dict(zip(entries,row))
    spare = iter(sorted(set(range(N))-set(row)))
    reset = [known[i] if i in known else next(spare) for i in range(N)]
    deck = reset.copy()
    for eye,h in zip(row,heads):
        assert eye==deck[h]
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if classes[h]:
            deck[K:] = deck[K:][::-1]
    return [],reset


def recover(rows,gap):
    extra = [set(),set()]
    log = []
    for _ in range(6):
        fit = solve(rows,gap,extra=extra,seconds=3)
        log.append(fit)
        if "heads" not in fit:
            return dict(status=fit["status"],rounds=log)
        traced = [state_trace(row,heads,fit["classes"]) for row,heads in zip(rows,fit["heads"])]
        if all(reset is not None for _,reset in traced):
            resets = [reset for _,reset in traced]
            return dict(status="SAT",rounds=log,resets=resets,
                        key_hash=sha256(bytes(resets[0]+resets[1]+fit["classes"])).hexdigest())
        candidates = sorted((j-i,p,i,j,same) for p,(invalid,_) in enumerate(traced)
                            for i,j,same in invalid)
        fit["added"] = []
        for _,p,i,j,same in candidates[:16]:
            assert (i,j,same) not in extra[p]
            extra[p].add((i,j,same))
            fit["added"].append((p,i,j,same))
    return dict(status="UNKNOWN",rounds=log)


source = ROOT/"data/corpus.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = [raw["W1"][40:96],raw["E2"][45:104]]
results = {}
for gap in (11,12):
    data,known,digest = plant(gap)
    control = recover(data,gap)
    assert control["status"]!="INFEASIBLE"
    case = recover(rows,gap) if control["status"]=="SAT" else None
    results[gap] = dict(plant=control,plant_hash=digest,target=case)
    print(gap,control["status"],None if case is None else case["status"],flush=True)
paths = (source,HERE/"LAZY_PLAN.md",HERE/"local.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"lazy_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
