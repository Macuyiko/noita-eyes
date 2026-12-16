from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

from run import ROOT, HERE, arithmetic, continuation, generate

N = 83
FULL = set(range(N))


def propagated(rows,k,shift):
    prefixes = {tuple(row[:i]) for row in rows for i in range(1,len(row)+1)}
    tree = {}
    for prefix in sorted(prefixes):
        tree.setdefault(prefix[:-1],[]).append(prefix)
    cut = [(p+shift)%N for p in range(N)]
    reverse = [N+k-1-p if p>=k else p for p in cut]
    deck = list(range(N))
    literal = deck[-shift:]+deck[:-shift]
    assert all(literal[cut[p]]==p for p in range(N))
    literal[k:] = reversed(literal[k:])
    assert all(literal[reverse[p]]==p for p in range(N))
    domains = {p:{} for p in prefixes|{()}}
    for parent in sorted(tree,key=len,reverse=True):
        root = domains[parent]
        for child in tree[parent]:
            root[child[-1]] = root.get(child[-1],FULL)&set(range(k))
            for card,allowed in domains[child].items():
                choices = {i for i in FULL if cut[i] in allowed or reverse[i] in allowed}
                root[card] = root.get(card,FULL)&choices
    for parent in sorted(tree,key=len):
        for child in tree[parent]:
            for card,allowed in domains[child].items():
                entry = domains[parent][card]
                allowed.intersection_update({cut[i] for i in entry}|{reverse[i] for i in entry})
    return tree,domains,cut,reverse


def solve(rows,k,shift):
    tree,domains,cut_map,reverse_map = propagated(rows,k,shift)
    if any(not choices for state in domains.values() for choices in state.values()):
        return dict(status="INFEASIBLE",seconds=0,branches=0)
    model = cp_model.CpModel()
    slots = {prefix:{eye:model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(choices)),
                           f"p{len(prefix)}_{eye}") for eye,choices in sorted(state.items())}
             for prefix,state in sorted(domains.items())}
    for state in slots.values():
        if len(state)>1:
            model.add_all_different(state.values())
    classes = [model.new_bool_var(f"class{h}") for h in range(k)]
    for parent,children in sorted(tree.items()):
        for child in children:
            bit = model.new_bool_var("update")
            model.add_element(slots[parent][child[-1]],classes,bit)
            for card,after in slots[child].items():
                before = slots[parent][card]
                allowed = domains[parent][card]
                if len(allowed)<=10:
                    model.add_allowed_assignments((before,bit,after),
                        [(p,b,m[p]) for p in sorted(allowed) for b,m in enumerate((cut_map,reverse_map))
                         if m[p] in domains[child][card]])
                else:
                    cut = model.new_int_var(0,82,"cut")
                    wrap = model.new_bool_var("wrap")
                    model.add(cut==before+shift-83*wrap)
                    reserve = model.new_bool_var("reserve")
                    model.add(cut>=k).only_enforce_if(reserve)
                    model.add(cut<k).only_enforce_if(~reserve)
                    model.add(after+cut==82+k).only_enforce_if(bit,reserve)
                    model.add(after==cut).only_enforce_if(~bit)
                    model.add(after==cut).only_enforce_if(~reserve)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.random_seed = 558
    status = solver.solve(model)
    case = dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches)
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        placed = {solver.value(pos):eye for eye,pos in slots[()].items()}
        spare = iter(sorted(FULL-slots[()].keys()))
        reset = [placed[p] if p in placed else next(spare) for p in range(N)]
        key = [reset,[solver.value(c) for c in classes]]
        assert all(arithmetic.replay(row,k,shift,key)==len(row) for row in rows)
        case["key"] = key
        case["key_hash"] = sha256(bytes(key[0]+key[1])).hexdigest()
    return case


if __name__=="__main__":
    controls = {}
    for k,shift in ((8,26),(39,39)):
        rows,digest = generate(k,shift)
        controls[str(k)] = solve(rows,k,shift)
        controls[str(k)]["plant_hash"] = digest
        print("plant",k,controls[str(k)]["status"],flush=True)
    assert solve([[0,0]],8,26)["status"]=="INFEASIBLE"
    assert all(c["status"]!="INFEASIBLE" for c in controls.values())
    results = {}
    source = ROOT/"data/corpus.json"
    if all("key" in c for c in controls.values()):
        rows = {n:r[1:] for n,r in json.loads(source.read_bytes())["full"].items()}
        fit = [r[:26] for r in rows.values()]
        for k,shift in ((8,26),(8,27),(39,39)):
            case = solve(fit,k,shift)
            if "key" in case:
                case["frozen"] = continuation(rows,k,shift,case["key"])
            results[f"{k},{shift}"] = case
            print(k,shift,case["status"],case["seconds"],flush=True)
    paths = (source,HERE/"PRUNED_PLAN.md",HERE/"run.py",Path(arithmetic.__file__),Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"pruned_result.json").write_text(json.dumps(dict(controls=controls,results=results,
        hashes=hashes),indent=2)+"\n")
