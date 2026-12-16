import hashlib
import itertools
import json
import random
import time
from pathlib import Path

import ortools
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [("E2",39,"E2",74,32),("E4",57,"E5",58,33),("E4",68,"W4",71,34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ties():
    return [[((a,p+j),(b,q+j)) for j in range(1,n)] for a,p,b,q,n in WINDOWS]


def decode(rows, ring):
    rings = [[c for c in ring if c != center] for center in range(len(ring))]
    return {(name,t):(rings[b].index(c) - rings[b].index(a)) % (len(ring)-1)
            for name,row in rows.items() for t,(a,b,c) in enumerate(zip(row[1:],row[2:],row[3:]),3)}


def planted(shape, seed):
    rng = random.Random(seed)
    ring = list(range(83))
    rng.shuffle(ring)
    tags = {(name,t):(name,t) for name,row in shape.items() for t in range(3,len(row))}
    def root(key):
        while tags[key] != key:
            key = tags[key]
        return key
    for group in ties():
        for x,y in group:
            tags[root(x)] = root(y)
    inputs = {r:rng.randrange(82) for r in sorted({root(key) for key in tags})}
    rings = [[c for c in ring if c != center] for center in range(83)]
    rows = {}
    for name,known in shape.items():
        row = known[:3]
        for t in range(3,len(known)):
            a,b = row[-2:]
            reduced = rings[b]
            row.append(reduced[(reduced.index(a)+inputs[root((name,t))])%82])
        rows[name] = row
    recovered = decode(rows,ring)
    assert all(recovered[key] == inputs[root(key)] for key in tags)
    return dict(seed=seed,ring=ring,rows=rows)


def preflight():
    checks = 0
    for ring in itertools.permutations(range(7)):
        q = {c:i for i,c in enumerate(ring)}
        for b in range(7):
            reduced = [c for c in ring if c != b]
            for a in reduced:
                for jump in range(6):
                    c = reduced[(reduced.index(a)+jump)%6]
                    rank_diff = q[c]-q[a]-int(q[c]>q[b])+int(q[a]>q[b])
                    assert rank_diff % 6 == jump
                    assert reduced[(reduced.index(c)-jump)%6] == a
                    checks += 1
    return checks


def build(rows, policy):
    model = cp_model.CpModel()
    rank = [model.new_int_var(0,82,f"q{c}") for c in range(83)]
    model.add_all_different(rank)
    model.add(rank[0]==0)
    greater = {}
    def above(x,y):
        if not (x,y) in greater:
            choice = model.new_bool_var(f"gt{x}_{y}")
            model.add(rank[x]>rank[y]).only_enforce_if(choice)
            model.add(rank[x]<rank[y]).only_enforce_if(choice.Not())
            greater[x,y] = choice
        return greater[x,y]
    def expression(cell):
        name,t = cell
        a,b,c = rows[name][t-2:t+1]
        assert a != b and b != c
        return rank[c]-rank[a]-above(c,b)+above(a,b)
    for i,group in enumerate(policy):
        for j,(left,right) in enumerate(group):
            turns = model.new_int_var(-1,1,f"turns{i}_{j}")
            model.add(expression(left)-expression(right)==82*turns)
    return model,rank


def test(label,rows,policies):
    begin = time.perf_counter()
    model,rank = build(rows,policies)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = 30
    solver.parameters.random_seed = 927
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    with (HERE/f"{label}.log").open("w",encoding="utf8") as log:
        def record(line):
            log.write(line+"\n")
        solver.log_callback = record
        status = solver.solve(model)
    result = dict(label=label,status=solver.status_name(status),wall=solver.wall_time,
                  branches=solver.num_branches,conflicts=solver.num_conflicts,
                  elapsed=time.perf_counter()-begin,log_sha256=sha(HERE/f"{label}.log"),
                  model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest())
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        ring = sorted(range(83),key=lambda c:solver.value(rank[c]))
        inputs = decode(rows,ring)
        assert all(inputs[a]==inputs[b] for group in policies for a,b in group)
        result.update(ring=ring, policy_scores=[sum(inputs[a]==inputs[b] for a,b in group) for group in ties()],
                      input_support=len(set(inputs.values())))
    print(result["label"],result["status"],result["wall"],result["branches"],result["conflicts"],result.get("policy_scores"),flush=True)
    return result


def main():
    output = HERE/"result.json"
    assert not output.exists() and ortools.__version__=="9.15.6755"
    path = ROOT/"data/corpus.json"
    rows = json.loads(path.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    checks = preflight()
    sources = [planted(rows,927000+i) for i in range(2)]
    (HERE/"sources.json").write_text(json.dumps(sources,indent=2))
    cases = []
    for i,s in enumerate(sources):
        known = decode(s["rows"],s["ring"])
        assert all(known[a]==known[b] for g in ties() for a,b in g)
        out = test(f"control{i}",s["rows"],ties())
        assert out["status"] in ["OPTIMAL","FEASIBLE","UNKNOWN"]
        cases.append(out)
    for i,policy in enumerate(ties()):
        cases.append(test(f"target{i+1}",rows,[policy]))
    cases.append(test("target_joint",rows,ties()))
    deps = [path,HERE/"sources.json",HERE/"run.py",HERE/"PLAN.md"]
    output.write_text(json.dumps(dict(cases=cases,preflight=checks,windows=WINDOWS,
        source_key_hashes=[hashlib.sha256(bytes(s["ring"])).hexdigest() for s in sources],
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps}),indent=2))


if __name__ == "__main__":
    main()
