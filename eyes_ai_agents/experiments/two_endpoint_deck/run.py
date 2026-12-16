from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIES = ROOT/"experiments/finite_permutation_state/run.py"
sys.path.insert(0,str(TIES.parent))
from run import ties


def windows(rows,start):
    result = {}
    for name,row in rows.items():
        previous = {}
        for t in range(start,len(row)):
            eye = row[t]
            if eye in previous:
                begin = previous[eye]
                final = {}
                for i in range(begin+1,t):
                    final[row[i]] = i
                result[name,t] = (name,begin),[(name,i) for i in final.values()]
            previous[eye] = t
    return result


def solve(rows,start,groups,hint=None):
    model = cp_model.CpModel()
    side = [model.new_bool_var(f"side{r}") for r in range(82)]
    rank,back = {},{}
    for name,row in rows.items():
        for t in range(start,len(row)):
            cell = name,t
            rank[cell] = model.new_int_var(1,81,f"rank{cell}")
            back[cell] = model.new_bool_var(f"back{cell}")
            model.add_element(rank[cell],side,back[cell])
    repeat = windows(rows,start)
    for cell,(anchor,final) in repeat.items():
        d = len(final)
        number_back = sum(back[event] for event in final)
        model.add(rank[cell]==d-number_back).only_enforce_if(back[anchor].Not())
        model.add(rank[cell]==82-number_back).only_enforce_if(back[anchor])
    for group in groups:
        for cell in group[1:]:
            model.add(rank[cell]==rank[group[0]])
    if hint:
        known_ranks,known_sides = hint
        for r,b in known_sides.items():
            model.add_hint(side[r],b)
        for cell,r in known_ranks.items():
            model.add_hint(rank[cell],r)
            model.add_hint(back[cell],known_sides[r])
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=12
    solver.parameters.num_search_workers=1
    status = solver.solve(model)
    result = dict(status=solver.status_name(status),seconds=solver.wall_time,repeats=len(repeat))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result.update(ranks={name:[solver.value(rank[name,t]) for t in range(start,len(row))]
                             for name,row in rows.items()},
                      sides=[solver.value(x) for x in side])
    return result


def plant(template,start,groups):
    rng = Random(535)
    heads = rng.sample(range(1,82),37)
    side = {rank:rng.randrange(2) for rank in heads}
    deck = rng.sample(range(83),83)
    fixed = {}
    for group in groups:
        head = rng.choice(heads)
        fixed.update(dict.fromkeys(group,head))
    ranks = {}
    rows = {}
    for name,row in template.items():
        local = deck.copy()
        result = row[:start]
        for t in range(start,len(row)):
            rank = fixed.get((name,t),rng.choice(heads))
            ranks[name,t] = rank
            eye = local.pop(rank)
            local.insert(len(local) if side[rank] else 0,eye)
            result.append(eye)
        rows[name]=result
    for cell,(anchor,final) in windows(rows,start).items():
        total = sum(side[ranks[event]] for event in final)
        expected = 82-total if side[ranks[anchor]] else len(final)-total
        assert ranks[cell]==expected
    return rows,(ranks,side)


def main():
    source = ROOT/"data/corpus.json"
    relations = ROOT/"experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    registered = json.loads(relations.read_bytes())["maximal"]
    groups = ties(registered,11,False)
    planted,hint = plant(rows,1,groups)
    gate = solve(planted,1,groups,hint)
    assert "ranks" in gate,gate
    print("plant",gate["status"],flush=True)
    results = {}
    for start,gap,trim in product((1,0),(11,12),(0,1)):
        entry = solve(rows,start,ties(registered,gap,trim))
        results[f"{start}_{gap}_{trim}"] = entry
        print(start,gap,trim,entry["status"],entry["seconds"],flush=True)
    paths = (source,relations,TIES,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,plant=gate,
        plant_rows=planted,hashes=hashes),indent=2)+"\n")


if __name__=="__main__":
    main()
