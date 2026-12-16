from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

from run import HERE, ROOT, N, compatible, signature

path = ROOT/"experiments/cut_reserve_inventory/run.py"
spec = spec_from_file_location("decoder",path)
decoder = module_from_spec(spec)
spec.loader.exec_module(decoder)


def literal(pattern,k,shift,mask):
    def search(deck,t,placed):
        if t==len(pattern):
            return True
        eye = pattern[t]
        for head in range(k):
            value = deck[head]
            if value!=eye and (value is not None or eye in placed):
                continue
            state = deck.copy()
            state[head] = eye
            for _ in range(shift):
                state.insert(0,state.pop())
            if mask>>head&1:
                state[k:] = state[k:][::-1]
            if search(state,t+1,placed|{eye}):
                return True
        return False
    return search([None]*N,0,set())


def audit_masks():
    patterns = {signature(word) for word in product(range(3),repeat=6)}
    for k,shift in ((2,2),(2,40),(3,29)):
        for pattern in patterns:
            want = sum(1<<m for m in range(1<<k) if literal(pattern,k,shift,m))
            assert compatible(pattern,k,shift,(1<<(1<<k))-1)[0]==want
    return len(patterns)*3


def solve(rows,k,shift,masks):
    prefixes = {tuple(row[:i]) for row in rows for i in range(1,len(row)+1)}
    needed = {}
    for prefix in prefixes:
        for i in range(len(prefix)):
            needed.setdefault(prefix[:i],set()).add(prefix[-1])
    model = cp_model.CpModel()
    slots = {prefix:{eye:model.new_int_var(0,N-1,"position") for eye in sorted(cards)}
             for prefix,cards in sorted(needed.items())}
    model.add_all_different(slots[()].values())
    classes = [model.new_bool_var(f"class{h}") for h in range(k)]
    model.add_allowed_assignments(classes,[[m>>h&1 for h in range(k)] for m in masks])
    for prefix in sorted(prefixes):
        before = slots[prefix[:-1]]
        head = before[prefix[-1]]
        model.add(head<k)
        bit = model.new_bool_var("update")
        model.add_element(head,classes,bit)
        for card,after in slots.get(prefix,{}).items():
            cut = model.new_int_var(0,N-1,"cut")
            wrap = model.new_bool_var("wrap")
            model.add(cut==before[card]+shift-N*wrap)
            reserve = model.new_bool_var("reserve")
            model.add(cut>=k).only_enforce_if(reserve)
            model.add(cut<k).only_enforce_if(~reserve)
            model.add(after+cut==N+k-1).only_enforce_if(bit,reserve)
            model.add(after==cut).only_enforce_if(~bit)
            model.add(after==cut).only_enforce_if(~reserve)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.random_seed = 559
    status = solver.solve(model)
    result = dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        placed = {solver.value(p):eye for eye,p in slots[()].items()}
        spare = iter(sorted(set(range(N))-slots[()].keys()))
        key = [[placed[i] if i in placed else next(spare) for i in range(N)],
               [solver.value(c) for c in classes]]
        assert sum(c<<h for h,c in enumerate(key[1])) in masks
        assert all(decoder.replay(row,k,shift,key)==len(row) for row in rows)
        result["key"] = key
        result["key_hash"] = sha256(bytes(key[0]+key[1])).hexdigest()
    return result


def generate(k,shift):
    rng = Random(55900+k)
    reset = rng.sample(range(N),N)
    true_mask = rng.randrange(1<<k)
    rows = []
    common = [rng.randrange(k) for _ in range(5)]
    for size,stem in ((3,24),(2,6),(1,9),(3,20)):
        prefix = common+[rng.randrange(k) for _ in range(stem-len(common))]
        for _ in range(size):
            deck = reset.copy()
            row = []
            for head in prefix+[rng.randrange(k) for _ in range(26-stem)]:
                row.append(deck[head])
                deck = deck[-shift:]+deck[:-shift]
                if true_mask>>head&1:
                    deck[k:] = reversed(deck[k:])
            rows.append(row)
    patterns = {signature(row[i:i+18]) for row in rows for i in range(9)
                if len(set(row[i:i+18]))<=14}
    domain = (1<<(1<<k))-1
    for motif in sorted(patterns,key=lambda p:(max(p),p))[:30]:
        domain,_ = compatible(motif,k,shift,domain)
    assert domain>>true_mask&1
    return rows,[m for m in range(1<<k) if domain>>m&1],sha256(
        bytes(reset)+true_mask.to_bytes(2,"little")).hexdigest()


if __name__=="__main__":
    audited = audit_masks()
    controls = {}
    for k,shift in ((8,26),(10,30)):
        rows,masks,digest = generate(k,shift)
        control = solve(rows,k,shift,masks)
        renamed = solve([[(17*x+5)%N for x in row] for row in rows],k,shift,masks)
        assert all(c["status"]!="INFEASIBLE" for c in (control,renamed))
        controls[k] = dict(original=control,renamed=renamed,masks=len(masks),plant_hash=digest)
        print("Plant",k,len(masks),control["status"],renamed["status"],flush=True)
    assert solve([[0,0]],8,26,list(range(256)))["status"]=="INFEASIBLE"
    source = ROOT/"data/corpus.json"
    prior = HERE/"result.json"
    rows = {n:r[1:] for n,r in json.loads(source.read_bytes())["full"].items()}
    results = {}
    for params,record in json.loads(prior.read_bytes())["results"].items():
        k,shift = map(int,params.split(","))
        if "key" not in controls[10 if k==10 else 8]["original"]:
            continue
        case = solve([row[:26] for row in rows.values()],k,shift,record["surviving"])
        if "key" in case:
            case["frozen_lengths"] = {n:decoder.replay(r,k,shift,case["key"]) for n,r in rows.items()}
        results[params] = case
        print(params,case["status"],case["seconds"],flush=True)
    paths = (source,prior,path,HERE/"JOINT_PLAN.md",HERE/"run.py",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"joint_result.json").write_text(json.dumps(dict(controls=controls,results=results,
        oracle_checks=audited,hashes=hashes),indent=2)+"\n")
