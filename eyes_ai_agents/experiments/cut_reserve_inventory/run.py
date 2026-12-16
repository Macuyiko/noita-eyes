from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT = 0.75


def solve(rows,k,shift):
    prefixes = {tuple(row[:i]) for row in rows for i in range(1,len(row)+1)}
    needed = {}
    for prefix in prefixes:
        for i in range(len(prefix)):
            needed.setdefault(prefix[:i],set()).add(prefix[-1])
    model = cp_model.CpModel()
    slots = {prefix:{card:model.new_int_var(0,82,f"p{len(prefix)}_{card}")
                     for card in sorted(cards)}
             for prefix,cards in sorted(needed.items())}
    model.add_all_different(slots[()].values())
    classes = [model.new_bool_var(f"class{h}") for h in range(k)]
    for prefix in sorted(prefixes):
        before = slots[prefix[:-1]]
        head = before[prefix[-1]]
        model.add(head<k)
        bit = model.new_bool_var("update")
        model.add_element(head,classes,bit)
        for card,after in slots.get(prefix,{}).items():
            cut = model.new_int_var(0,82,"cut")
            wrap = model.new_bool_var("wrap")
            model.add(cut==before[card]+shift-83*wrap)
            reserve = model.new_bool_var("reserve")
            model.add(cut>=k).only_enforce_if(reserve)
            model.add(cut<k).only_enforce_if(~reserve)
            model.add(after+cut==82+k).only_enforce_if(bit,reserve)
            model.add(after==cut).only_enforce_if(~bit)
            model.add(after==cut).only_enforce_if(~reserve)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = LIMIT
    solver.parameters.random_seed = 557
    status = solver.solve(model)
    case = dict(status=solver.status_name(status),seconds=solver.wall_time,
                branches=solver.num_branches)
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        placed = {solver.value(p):card for card,p in slots[()].items()}
        spare = iter(sorted(set(range(83))-slots[()].keys()))
        reset = [placed[i] if i in placed else next(spare) for i in range(83)]
        key = [reset,[solver.value(c) for c in classes]]
        assert all(replay(row,k,shift,key)==len(row) for row in rows)
        case["key"] = key
        case["key_hash"] = sha256(bytes(key[0]+key[1])).hexdigest()
    return case


def replay(row,k,shift,key):
    reset,classes = key
    deck = reset.copy()
    for t,eye in enumerate(row):
        head = deck.index(eye)
        if head>=k:
            return t
        deck = deck[-shift:]+deck[:-shift]
        if classes[head]:
            deck[k:] = reversed(deck[k:])
    return len(row)


def inventory(prior,excluded):
    return sorted((k,s) for name,(status,_) in prior.items()
                  for k,s in [tuple(map(int,name.split(",")))]
                  if status=="SAT" and s<=83-s and name not in excluded)


if __name__=="__main__":
    corpus = ROOT/"data/corpus.json"
    local = ROOT/"experiments/cut_reserve_motifs/long_result.json"
    old = ROOT/"experiments/cut_reserve_sat/audit_result.json"
    synthetic = ROOT/"experiments/cut_reserve_joint/result.json"
    plant = json.loads(synthetic.read_bytes())["plant"]["prefix"]["plant_rows"]
    controls = [solve(plant,5,27),solve([[(17*x+5)%83 for x in row] for row in plant],5,27)]
    assert all("key" in case for case in controls),controls
    print("plant gates passed",flush=True)
    rows = {n:r[1:] for n,r in json.loads(corpus.read_bytes())["full"].items()}
    assert sum(map(len,rows.values()))==1027
    fit = [row[:14] for row in rows.values()]
    excluded = json.loads(old.read_bytes())["audit"]
    calibration = {}
    for parameters in excluded:
        k,s = map(int,parameters.split(","))
        calibration[parameters] = solve(fit,k,s)
    assert all(case["status"]=="INFEASIBLE" for case in calibration.values()),calibration
    prior = json.loads(local.read_bytes())["results"]["1"]["outcomes"]
    pairs = inventory(prior,excluded)
    assert len(pairs)==267
    results = {}
    counts = Counter()
    for index,(k,s) in enumerate(pairs,1):
        case = solve(fit,k,s)
        if "key" in case:
            case["frozen_lengths"] = {n:replay(row,k,s,case["key"]) for n,row in rows.items()}
        results[f"{k},{s}"] = case
        counts[case["status"]] += 1
        if index%25==0 or index==len(pairs):
            print(index,dict(counts),flush=True)
    paths = (corpus,local,old,synthetic,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,counts=counts,
        controls=controls,calibration=calibration,hashes=hashes),indent=2)+"\n")
