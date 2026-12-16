import hashlib
import json
import runpy
from pathlib import Path

import ortools
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CENTER = HERE.parent/"suffix_ring_centered_solver/run.py"
BOUND = HERE.parent/"suffix_ring_boundary/run.py"
N927 = HERE.parent/"suffix_ring_jump"
N929 = HERE.parent/"suffix_ring_short_sums"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def arithmetic(equations):
    active = sorted({c for e in equations for triple in [e["left"],e["right"]] for c in triple})
    model = cp_model.CpModel()
    ranks = {c:model.new_int_var(0,82,f"q{c}") for c in active}
    model.add_all_different(list(ranks.values()))
    a,b,c = active[:3]
    model.add(ranks[a]==0)
    model.add(ranks[b]<ranks[c])
    compare = {}
    def gt(x,y):
        i,j = sorted((x,y))
        if (i,j) not in compare:
            flag = model.new_bool_var(f"sgn_{i}_{j}")
            model.add(ranks[i]>ranks[j]).only_enforce_if(flag)
            model.add(ranks[i]<ranks[j]).only_enforce_if(flag.Not())
            compare[i,j] = flag
        flag = compare[i,j]
        return flag if x==i else flag.Not()
    def jump(triple):
        a,b,c = triple
        return 0 if a==c else ranks[c]-ranks[a]-gt(c,b)+gt(a,b)
    for i,e in enumerate(equations):
        period = model.new_int_var(-1,1,f"wrap{i}")
        model.add(jump(e["left"])-jump(e["right"])==82*period)
    assert not model.validate()
    return model,ranks


def reflect_and_rotate(ring,ranks):
    a,b,c = sorted(ranks)[:3]
    i = ring.index(a)
    ordered = ring[i:]+ring[:i]
    if ordered.index(b)>ordered.index(c):
        ordered = [a]+ordered[:0:-1]
    assert ordered.index(b)<ordered.index(c)
    return ordered


def pin(model,ranks,ring):
    clone = model.clone()
    for c,rank in ranks.items():
        clone.add(clone.get_int_var_from_proto_index(rank.index)==ring.index(c))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 5
    result = solver.solve(clone)
    assert result in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    return dict(status=solver.status_name(result),ring=ring,seconds=solver.wall_time)


def solve(label,model,ranks,rows,equations,literal,model_details):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = 30
    solver.parameters.random_seed = 927
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = HERE/f"{label}.log"
    with log.open("w",encoding="utf8") as handle:
        solver.log_callback = lambda line: handle.write(line+"\n")
        status = solver.solve(model)
    result = dict(label=label,status=solver.status_name(status),wall=solver.wall_time,
                  branches=solver.num_branches,conflicts=solver.num_conflicts,
                  active_labels=len(ranks),model_details=model_details,
                  log_sha256=sha(log),model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        used = {solver.value(q):c for c,q in ranks.items()}
        assert len(used)==len(ranks)
        remainder = iter(c for c in range(83) if c not in ranks)
        ring = [used[slot] if slot in used else next(remainder) for slot in range(83)]
        result.update(ring=ring,input_support=literal(rows,ring,equations))
    (HERE/f"{label}.json").write_text(json.dumps(result,indent=2))
    print(result["label"],result["status"],result["wall"],result["branches"],result["conflicts"],len(ranks),flush=True)
    return result


def main():
    out = HERE/"result.json"
    assert not out.exists() and ortools.__version__=="9.15.6755"
    prior = runpy.run_path(str(CENTER))
    projection = runpy.run_path(str(BOUND))["projected"]
    sources_path = N927/"sources.json"
    sources = read(sources_path)
    raw = ROOT/"data/corpus.json"
    rows = read(raw)["full"]
    old_path = N929/"result.json"
    old = read(old_path)["results"]
    assert all(sum(map(len,r.values()))==1036 for r in [rows]+[s["rows"] for s in sources])
    controls = []
    for i,case in enumerate(old):
        groups = [[e for e in case["equations"] if e["policy"]==k] for k in range(3)]
        selected = [e for group in groups for e in group[1:]]
        assert [len(group)-1 for group in groups]==[30,31,32]
        bounds = projection(selected)
        simple,active = arithmetic(selected)
        center,ranks,details = prior["build"](selected,bounds,False)
        if i<2:
            source = sources[i]
            ring = source["ring"]
            assert prior["literal"](source["rows"],ring,selected)>0
            controls.append(dict(arithmetic=pin(simple,active,reflect_and_rotate(ring,active)),
                                 centered=prior["validate_known"](source["rows"],ring,selected,center,ranks),
                                 bounds=bounds))
    outcomes = [solve("deleted_rank",simple,active,rows,selected,prior["literal"],{}),
                solve("centered",center,dict(enumerate(ranks)),rows,selected,prior["literal"],details)]
    paths = [raw,sources_path,old_path,CENTER,BOUND,HERE/"run.py",HERE/"PLAN.md"]
    out.write_text(json.dumps(dict(outcomes=outcomes,controls=controls,retained=selected,bounds=bounds,
        source_key_hashes=[hashlib.sha256(bytes(s["ring"])).hexdigest() for s in sources],
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),indent=2))


if __name__=="__main__":
    main()
