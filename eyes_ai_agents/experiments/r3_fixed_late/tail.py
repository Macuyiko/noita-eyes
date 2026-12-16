"""Extend fixed triggers into a short block with free trigger schedules."""

import hashlib
import json
from pathlib import Path
from time import monotonic

from run import HERE, ROOT, SEED, cp_model, decrypt, descriptor, digest, make_model, stage


def extend(rows,n,k,s,schedule,extra):
    built = make_model(rows,n,k,s,schedule)
    if built is None:
        return None
    model, lookup, gamma = built
    _, arcs, _ = stage(rows,n,k,s,schedule)
    t,first_card,u,a,b,end,_ = schedule

    def rotated(place, offset, name):
        if not offset:
            return place
        result = model.new_int_var(0,n-1,name)
        model.add_allowed_assignments([place,result],[(p,(p-offset)%n) for p in range(n)])
        return result

    def locate(history, card):
        key = (history,card)
        if key not in lookup:
            place = model.new_int_var(0,n-1,f"ancestor_{history}_{card}")
            lookup[key] = place
            if history:
                parent, offset = arcs[history]
                idx = rotated(locate(parent,card),offset,f"in_{history}_{card}")
                model.add_element(idx,gamma,place)
        return lookup[key]

    for p,row in enumerate(rows):
        suffix = row[end:min(len(row),end+extra+1)]
        if len(suffix) < 2:
            continue
        history = (t,) if row[t] == first_card else ()
        if row[u] == (b if history else a):
            history = (*history,u)
        shift = s*(end-(history[-1]+1 if history else 1)) % n
        positions = {c:rotated(locate(history,c),shift,f"tail_initial_{p}_{c}") for c in set(suffix)}
        for i,label in enumerate(suffix):
            head = positions[label]
            model.add(head < k)
            if i == len(suffix)-1:
                break
            trigger = model.new_bool_var(f"tail_flag_{p}_{i}")
            model.add(head == 0).only_enforce_if(trigger)
            model.add(head != 0).only_enforce_if(trigger.negated())
            next_places = {}
            for c in set(suffix[i+1:]):
                pos = positions[c]
                next_pos = model.new_int_var(0,n-1,f"tail_pos_{p}_{i}_{c}")
                normal = rotated(pos,s,f"tail_rotate_{p}_{i}_{c}")
                custom = model.new_int_var(0,n-1,f"tail_gamma_{p}_{i}_{c}")
                model.add_element(pos,gamma,custom)
                model.add(next_pos == custom).only_enforce_if(trigger)
                model.add(next_pos == normal).only_enforce_if(trigger.negated())
                next_places[c] = next_pos
            positions = next_places
    model.add_all_different([v for (h,_),v in lookup.items() if not h])
    return model,lookup,gamma


def solve(case,tag,extra):
    n,k,s,rows,schedule = (case[x] for x in ("n","k","s","rows","schedule"))
    start = monotonic()
    model,lookup,gamma = extend(rows,n,k,s,schedule,extra)
    assert model.validate() == ""
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = 75
    solver.parameters.random_seed = SEED
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    path = HERE/f"tail_{tag}.log"
    with path.open("w",encoding="utf-8") as stream:
        solver.log_callback = stream.write
        status = solver.solve(model)
    result = dict(status=solver.status_name(status),wall=solver.wall_time,branches=solver.num_branches,
                  conflicts=solver.num_conflicts,total=monotonic()-start,
                  log_sha256=digest(path),key=None,stats=model.model_stats())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        sites = {solver.value(v):c for (h,c),v in lookup.items() if not h}
        unused = iter(sorted(set(range(n)).difference(sites.values())))
        root = [sites[p] if p in sites else next(unused) for p in range(n)]
        inv = [solver.value(v) for v in gamma]
        key = dict(root=root,gamma=inv)
        result["key"] = key
        result["freeze_sha256"] = hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()
        decoded = decrypt(rows,root,inv,s,k)
        assert descriptor(rows,decoded,schedule[5]) == schedule[:6]
        through = schedule[5]+extra
        assert all(len(t) >= min(through,len(r)-1) for r,t in zip(rows,decoded,strict=True))
        result["decoded"] = decoded
    print(tag,result["status"],round(result["wall"],3),result["branches"],flush=True)
    return result


def main():
    prior = HERE/"result.json"
    doc = json.loads(prior.read_bytes())
    extra = 8
    selected = {}
    if doc["gate"]:
        for tag in ("plant27","plant37"):
            selected[tag] = solve(doc["cases"][tag]["case"],tag,extra)
    passed = all(tag in selected and selected[tag]["key"] is not None for tag in ("plant27","plant37"))
    if passed:
        for tag in ("eyes27","eyes37"):
            selected[tag] = solve(doc["cases"][tag]["case"],tag,extra)
    inputs = [prior,Path(__file__),HERE/"run.py",HERE/"TAIL_PLAN.md"]
    data = dict(extra=extra,gate=passed,outcomes=selected,
                hashes={str(p.relative_to(ROOT)):digest(p) for p in inputs})
    (HERE/"tail.json").write_text(json.dumps(data,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
