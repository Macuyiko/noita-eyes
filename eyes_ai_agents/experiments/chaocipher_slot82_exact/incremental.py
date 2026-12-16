import ast,json
from hashlib import sha256
from pathlib import Path
from random import Random
from time import monotonic

from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
old = here/"run.py"
scope = {"n":83,"Random":Random}
defs = [x for x in ast.parse(old.read_bytes()).body
        if isinstance(x,ast.FunctionDef) and x.name in ("mapping","replay","plant")]
exec(compile(ast.Module(body=defs,type_ignores=[]),str(old),"exec"),scope)
mapping,replay,plant = [scope[x] for x in ("mapping","replay","plant")]
maps = [mapping(r) for r in range(83)]


def solve(row):
    stop = monotonic()+35
    model = cp_model.CpModel()
    active = [model.new_bool_var(f"a{i}") for i in range(83)]
    for i in range(83):
        model.add(sum(active[(i+j)%83] for j in range(4))<=1)
    reads = [model.new_int_var(0,82,f"r{i}") for i in range(len(row))]
    for r in reads:
        model.add_element(r,active,1)
    model.add(reads[0]==0)
    tracks = {}

    def track(start,end):
        if (start,end) in tracks:
            return tracks[start,end]
        if start==end:
            return reads[start]
        previous = track(start,end-1)
        after = model.new_int_var(0,82,f"pos_{start}_{end}")
        tracks[start,end]=after
        wrap = model.new_bool_var(f"out_{start}_{end}")
        if end==start+1:
            model.add(after==previous+2-83*wrap)
            return after
        offset = model.new_int_var(0,82,f"offset_{start}_{end}")
        lift = model.new_bool_var(f"lift_{start}_{end}")
        model.add(offset==previous-reads[end-1]+83*lift)
        flags = [model.new_bool_var(f"case_{start}_{end}_{i}") for i in range(3)]
        model.add_exactly_one(flags)
        model.add(offset==1).only_enforce_if(flags[0])
        model.add_linear_constraint(offset,2,41).only_enforce_if(flags[1])
        model.add_linear_expression_in_domain(offset,
            cp_model.Domain.from_intervals([(0,0),(42,82)])).only_enforce_if(flags[2])
        model.add(after==previous+42*flags[0]+flags[1]+2*flags[2]-83*wrap)
        return after

    latest = {}
    for t,x in enumerate(row):
        if x in latest:
            model.add(track(latest[x],t)==reads[t])
        latest[x]=t
    added = set()
    rounds = 0
    while monotonic()<stop:
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.max_time_in_seconds = max(.001,stop-monotonic())
        status = solver.solve(model)
        rounds+=1
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            return dict(status=solver.status_name(status),rounds=rounds,inequalities=len(added))
        values = [solver.value(x) for x in reads]
        deck = list(range(83))
        origin = {}
        labels = {}
        violations = []
        for t,(r,eye) in enumerate(zip(values,row)):
            token = deck[r]
            if token in origin and row[origin[token]]!=eye:
                violations.append((origin[token],t))
            origin[token]=t
            labels[token]=eye
            deck = [deck[p] for p in maps[r]]
        if not violations:
            assert len(labels)==len(set(row))
            extras = iter(sorted(set(range(83))-set(labels.values())))
            key = [labels[x] if x in labels else next(extras) for x in range(83)]
            out = dict(status="SAT",rounds=rounds,inequalities=len(added),
                       active=sorted(set(values)),key=key,reads=values)
            assert replay(row,out)["matched"]==len(row)
            return out
        for a,b in sorted(violations,key=lambda pair:pair[1]-pair[0])[:8]:
            assert (a,b) not in added
            added.add((a,b))
            model.add(track(a,b)!=reads[b])
        model.clear_hints()
        for r,v in zip(reads,values):
            model.add_hint(r,v)
    return dict(status="UNKNOWN",rounds=rounds,inequalities=len(added))


source = root/"data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
sample = plant()
gate = solve(sample[:32])
print("plant",gate["status"],gate["rounds"],gate["inequalities"],flush=True)
result = None
if gate["status"]=="SAT":
    gate["flank"] = replay(sample,gate)["matched"]-32
    result = solve(rows["W1"][20:52])
    print("actual",result["status"],result["rounds"],result["inequalities"],flush=True)
    if result["status"]=="SAT":
        result["flank"] = replay(rows["W1"][20:],result)["matched"]-32
paths = (source,old,here/"INCREMENTAL_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"incremental.json").write_text(json.dumps(dict(plant=gate,actual=result,hashes=hashes),indent=2)+"\n")
