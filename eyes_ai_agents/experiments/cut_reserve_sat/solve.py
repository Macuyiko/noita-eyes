from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = ROOT/"experiments/cut_reserve_joint"
sys.path.insert(0,str(PREVIOUS))
from run import prefix_edges, replay

N = 83


def solve(rows,k,shift):
    edges = prefix_edges(rows)
    needed = [set() for _ in range(len(edges)+1)]
    reads = [set() for _ in needed]
    for parent,child,eye in reversed(edges):
        reads[parent].add(eye)
        needed[parent].add(eye)
        needed[parent].update(needed[child])
    model = cp_model.CpModel()
    slots = [{eye:model.new_int_var(0,k-1 if eye in reads[node] else N-1,
                                  f"p{node}_{eye}") for eye in sorted(labels)}
             for node,labels in enumerate(needed)]
    for state in slots:
        if len(state)>1:
            model.add_all_different(state.values())
    classes = [model.new_bool_var(f"c{h}") for h in range(k)]
    transitions = []
    for slot in range(N):
        cut = (slot+shift)%N
        transitions.append((slot,0,cut))
        transitions.append((slot,1,N+k-1-cut if cut>=k else cut))
    for parent,child,eye in edges:
        bit = model.new_bool_var(f"u{child}")
        model.add_element(slots[parent][eye],classes,bit)
        for card,after in slots[child].items():
            model.add_allowed_assignments((slots[parent][card],bit,after),transitions)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 8
    solver.parameters.random_seed = 556
    status = solver.solve(model)
    key = None
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        reset = [-1]*N
        for card,pos in slots[0].items():
            reset[solver.value(pos)] = card
        unused = iter(sorted(set(range(N))-slots[0].keys()))
        key = ([next(unused) if card<0 else card for card in reset],
               [solver.value(bit) for bit in classes])
        assert all(replay(row,k,shift,key)==len(row) for row in rows)
    return dict(status=solver.status_name(status),key=key,seconds=solver.wall_time,
                nodes=len(edges),positions=sum(map(len,slots)),branches=solver.num_branches)


def full_plant():
    rng = Random(556)
    deck = rng.sample(range(N),N)
    classes = [0,1,0,1,1]
    digest = sha256(bytes(deck+classes)).hexdigest()
    row = []
    for _ in range(102):
        h = rng.randrange(5)
        row.append(deck[h])
        deck = deck[-27:]+deck[:-27]
        if classes[h]:
            deck[5:] = reversed(deck[5:])
    return row,digest


def run(name,rows,k,shift):
    result = solve(rows,k,shift)
    print(name,{p:v for p,v in result.items() if p!="key"},flush=True)
    return result


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    previous = PREVIOUS/"result.json"
    prior = json.loads(previous.read_bytes())
    prefix = prior["plant"]["prefix"]["plant_rows"]
    full,full_hash = full_plant()
    controls = {}
    for name,rows in (("prefix",prefix),("renamed",[[(17*x+5)%N for x in row] for row in prefix]),
                      ("full",[full]),("double",[[0,0]])):
        controls[name] = run(name,rows,5,27)
    assert controls["double"]["status"]=="INFEASIBLE"
    assert all(controls[name]["status"]!="INFEASIBLE" for name in ("prefix","renamed","full"))
    rows = {n:r[1:] for n,r in json.loads(source.read_bytes())["full"].items()}
    assert sum(map(len,rows.values()))==1027
    results = {}
    for params in prior["results"]:
        k,shift = map(int,params.split(","))
        cases = {}
        for gate,name,target in (("prefix","prefix",[r[:14] for r in rows.values()]),
                                 ("full","W1",[rows["W1"]])):
            if controls[gate]["key"] is None:
                continue
            result = run(f"{params} {name}",target,k,shift)
            if result["key"]:
                result["frozen_lengths"] = {n:replay(r,k,shift,result["key"]) for n,r in rows.items()}
            cases[name] = result
        results[params] = cases
    paths = (source,previous,PREVIOUS/"run.py",HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(controls=controls,results=results,
        hashes=hashes,full_plant_hash=full_hash),indent=2)+"\n")
