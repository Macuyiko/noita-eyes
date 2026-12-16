from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
result = json.loads((HERE/"result.json").read_bytes())
for path,digest in result["hashes"].items():
    assert sha256((ROOT/path).read_bytes()).hexdigest()==digest
corpus = json.loads((ROOT/"data/corpus.json").read_bytes())["full"]


def arithmetic(rows,k,shift):
    prefixes = {tuple(row[:i]) for row in rows for i in range(1,len(row)+1)}
    needed = {}
    for prefix in prefixes:
        for i in range(len(prefix)):
            needed.setdefault(prefix[:i],set()).add(prefix[-1])
    model = cp_model.CpModel()
    slots = {prefix:{card:model.new_int_var(0,82,"position") for card in sorted(cards)}
             for prefix,cards in sorted(needed.items())}
    model.add_all_different(slots[()].values())
    classes = [model.new_bool_var("class") for _ in range(k)]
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
    solver.parameters.max_time_in_seconds = 12
    status = solver.solve(model)
    return solver.status_name(status),solver.wall_time


def replay(rows,key):
    for row in rows:
        deck,classes = key
        deck = deck.copy()
        for eye in row:
            head = deck.index(eye)
            assert head<5
            # Use a literal dequeue/reinsert cut.
            for _ in range(27):
                deck.insert(0,deck.pop())
            if classes[head]:
                deck[5:] = deck[5:][::-1]


plant = json.loads((ROOT/"experiments/cut_reserve_joint/result.json").read_bytes())[
    "plant"]["prefix"]["plant_rows"]
replay(plant,result["controls"]["prefix"]["key"])
replay([[(17*x+5)%83 for x in r] for r in plant],result["controls"]["renamed"]["key"])
assert arithmetic([[0,0]],5,27)[0]=="INFEASIBLE"
assert arithmetic(plant,5,27)[0] in ("OPTIMAL","FEASIBLE")
audit = {}
for parameters,cases in result["results"].items():
    k,shift = map(int,parameters.split(","))
    status,seconds = arithmetic([r[1:15] for r in corpus.values()],k,shift)
    assert status in ("INFEASIBLE","UNKNOWN"),(parameters,status,cases)
    audit[parameters] = dict(status=status,seconds=seconds)
    print(parameters,status,seconds,flush=True)
(HERE/"audit_result.json").write_text(json.dumps(dict(audit=audit,hashes={
    p.name:sha256(p.read_bytes()).hexdigest()
    for p in (Path(__file__),HERE/"result.json")}),indent=2)+"\n")
