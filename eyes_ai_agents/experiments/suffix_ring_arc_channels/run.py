import hashlib
import itertools
import json
import runpy
from pathlib import Path

import ortools
from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
SOURCE = HERE.parent / "suffix_ring_jump/sources.json"
POLICY = HERE.parent / "suffix_ring_all_inside/result.json"
DEPENDENCIES = HERE.parent / "suffix_ring_omission_syndrome/result.json"
PROJECT = HERE.parent / "suffix_ring_cyclic_projection/run.py"
P = 83


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="ascii")


def check_arcs():
    count = 0
    for n in range(2, 10):
        for a, b, c in itertools.product(range(n), repeat=3):
            if a == b or b == c:
                continue
            remaining = [j for j in range(n) if j != b]
            expected = (remaining.index(c) - remaining.index(a)) % (n - 1)
            flag = int(b > a) - int(b > c) + int(a > c)
            assert flag in (0,1)
            assert c-a + n*int(a>c) - flag == expected
            count += 1
    return count


def centered(c):
    return (c+41) % P - 41


def row_sum(pairs, weights):
    result = [0] * P
    for (left, right), w in zip(pairs, weights, strict=True):
        for word, sign in [(left,1), (right,-1)]:
            a, _, c = word
            result[c] += sign*w
            result[a] -= sign*w
    return result


def build(pairs, system, projection):
    model = cp_model.CpModel()
    active = sorted({x for words in pairs for word in words for x in word})
    rank = {x:model.new_int_var(0,P-1,f"rank_{x}") for x in active}
    model.add_all_different(list(rank.values()))
    model.add(rank[active[0]] == 0)
    pair_flags = {}
    arc_flags = {}

    def before(a,b):
        assert a != b
        x,y = sorted((a,b))
        if (x,y) not in pair_flags:
            flag = model.new_bool_var(f"before_{x}_{y}")
            model.add(rank[x] < rank[y]).only_enforce_if(flag)
            model.add(rank[x] > rank[y]).only_enforce_if(~flag)
            pair_flags[x,y] = flag
        flag = pair_flags[x,y]
        return flag if a == x else ~flag

    def arc(word):
        if word not in arc_flags:
            a,b,c = word
            if a == c:
                arc_flags[word] = (0,0)
            else:
                wrap = before(c,a)
                skipped = model.new_bool_var(f"inside_{a}_{b}_{c}")
                model.add(skipped == before(a,b) - before(c,b) + wrap)
                arc_flags[word] = (wrap,skipped)
        return arc_flags[word]

    omissions, wraps = [], []
    norders = 0
    for left,right in pairs:
        lw, lo = arc(left)
        rw, ro = arc(right)
        omissions.append(lo-ro)
        wraps.append(lw-rw)
        a,_,c = left
        x,_,z = right
        model.add(rank[c]-rank[a]-rank[z]+rank[x] + P*wraps[-1] == omissions[-1])
        for circle in projection["local_orders"](set(left+right)):
            if projection["gap_support"](circle,left,right,P):
                continue
            for shift in range(len(circle)):
                order = circle[shift:]+circle[:shift]
                if active[0] in order and active[0] != order[0]:
                    continue
                model.add_bool_or([~before(first,second) for first,second in itertools.pairwise(order)])
                norders += 1

    short = wrap_short = collisions = 0
    for i,v in enumerate(system["left_nullspace"]):
        weights = [centered(x) for x in v]
        lhs = row_sum(pairs, weights)
        assert all(x % P == 0 for x in lhs)
        span = sum(map(abs,weights))
        expr = cp_model.LinearExpr.weighted_sum(omissions, weights)
        if span < P:
            model.add(expr == 0)
            short += 1
            if not any(lhs):
                model.add(cp_model.LinearExpr.weighted_sum(wraps, weights) == 0)
                wrap_short += 1
        else:
            quotient = model.new_int_var(-(span//P), span//P, f"quotient_{i}")
            model.add(expr == P*quotient)

    for event in system["collisions"]:
        x,y = event["labels"]
        weights = [0] * len(pairs)
        for i,w in event["weights"]:
            weights[i] = centered(w)
        expected = [0] * P
        expected[x],expected[y] = -1,1
        assert [(v-w)%P for v,w in zip(row_sum(pairs,weights),expected,strict=True)] == [0]*P
        span = sum(map(abs,weights))
        if len(event["weights"]) <= 12 and span < P:
            model.add(cp_model.LinearExpr.weighted_sum(omissions,weights) != 0)
            collisions += 1
    assert not model.validate()
    return model, rank, dict(orientation_clauses=norders, modular_dependencies=len(system["left_nullspace"]),
        dense_dependencies=len(system["left_nullspace"])-short, small_exact_dependencies=short,
        exact_wrap_dependencies=wrap_short, sparse_collision_constraints=collisions)


def replay(rows, ring, equations):
    assert sorted(ring) == list(range(P))
    decoded = {}
    for panel, row in rows.items():
        for j in range(3, len(row)):
            a,b,c = row[j-2:j+1]
            reduced = [x for x in ring if x != b]
            idx = reduced.index(a)
            jump = (reduced.index(c) - idx) % (P-1)
            assert reduced[(idx+jump)%(P-1)] == c
            decoded[panel,j] = jump
    assert len(decoded) == 1009
    assert all(decoded[tuple(e["cells"][0])] == decoded[tuple(e["cells"][1])] for e in equations)
    return len(set(decoded.values()))


def solver_for(workers, seconds):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.random_seed = 939
    return solver


def normalized(ring, start):
    j = ring.index(start)
    return ring[j:] + ring[:j]


def pinned(model, rank, ring):
    clone = model.clone()
    for j,c in enumerate(normalized(ring, min(rank))):
        if c in rank:
            clone.add(clone.get_int_var_from_proto_index(rank[c].index) == j)
    solver = solver_for(1, 5)
    status = solver.solve(clone)
    assert status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    return solver.status_name(status)


def attempt(label, model, rank, rows, eqs, planted, limit):
    solver = solver_for(16, limit)
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = HERE / f"{label}.log"
    with log.open("w", encoding="ascii") as handle:
        solver.log_callback = lambda line: handle.write(line+"\n")
        status = solver.solve(model)
    result = dict(label=label, status=solver.status_name(status), wall=solver.wall_time,
        branches=solver.num_branches, conflicts=solver.num_conflicts, log_sha256=digest(log.read_bytes()))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        assigned = {solver.value(r):c for c,r in rank.items()}
        assert len(assigned) == len(rank)
        unused = iter(sorted(set(range(P))-rank.keys()))
        ring = [assigned[i] if i in assigned else next(unused) for i in range(P)]
        result.update(ring=ring, ring_sha256=digest(bytes(ring)), input_support=replay(rows,ring,eqs))
        if planted:
            true = normalized(planted, min(rank))
            result["exact_planted_ring_up_to_dihedral"] = ring in [true,true[:1]+true[:0:-1]]
    print(label, result["status"], result["wall"], result["branches"], result["conflicts"], flush=True)
    return result


def main():
    output = HERE / "result.json"
    assert not output.exists() and ortools.__version__ == "9.15.6755"
    projection = runpy.run_path(str(PROJECT))
    src = read(SOURCE)
    location = read(POLICY)["retained"]
    assert [sum(e["policy"] == k for e in location) for k in range(3)] == [30,31,32]
    cases = read(DEPENDENCIES)["cases"]
    data = [row["rows"] for row in src] + [read(CORPUS)["full"]]
    plan = HERE / "PLAN.md"
    ref = [CORPUS, SOURCE, POLICY, DEPENDENCIES, PROJECT, plan, Path(__file__).resolve()]
    result = dict(hashes={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in ref},
                  arc_preflight=check_arcs(), preflight=[], outcomes=[])
    models = []
    for i,(rows,case) in enumerate(zip(data,cases,strict=True)):
        assert sum(map(len,rows.values())) == 1036
        equations = case["equations"]
        assert [(e["policy"],e["cells"]) for e in equations] == [(e["policy"],e["cells"]) for e in location]
        pairs = [tuple(tuple(rows[p][j-2:j+1]) for p,j in e["cells"]) for e in equations]
        assert pairs == [(tuple(e["left"]),tuple(e["right"])) for e in equations]
        model, rank, info = build(pairs,case["policies"][-1],projection)
        info.update(active=len(rank), model_sha256=digest(str(model.proto).encode()))
        if i < 2:
            ring = src[i]["ring"]
            info.update(pinned=pinned(model,rank,ring), key_sha256=digest(bytes(ring)),
                        input_support=replay(rows,ring,equations))
        models.append((model,rank,rows,equations))
        result["preflight"].append(info)
    save(output,result)
    print("preflight", result["preflight"], flush=True)
    for i,(label,args) in enumerate(zip(("control0","control1","eyes"),models,strict=True)):
        if i==2 and not all("ring" in r for r in result["outcomes"]):
            result["outcomes"].append(dict(label=label,status="NOT_RUN_CONTROL_GATE"))
        else:
            result["outcomes"].append(attempt(label,*args,src[i]["ring"] if i<2 else None,25 if i<2 else 40))
        save(output,result)


if __name__ == "__main__":
    main()
