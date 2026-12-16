import hashlib
import itertools
import json
import time
from pathlib import Path

import ortools
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N927 = HERE.parent/"suffix_ring_jump"
N929 = HERE.parent/"suffix_ring_short_sums"
N = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def centered(x,n):
    return (x+n//2)%n-n//2


def preflight():
    checked = 0
    for tail in itertools.permutations(range(1,7)):
        ring = (0,*tail)
        q = {c:i for i,c in enumerate(ring)}
        for a,b,c in itertools.product(range(7),repeat=3):
            if a==b or b==c:
                continue
            u = 0 if a==c else 1
            if u:
                omit = int(q[b]>q[a])-int(q[b]>q[c])+int(q[a]>q[c])
            else:
                omit = 0
            reduced = [x for x in ring if x!=b]
            literal = (reduced.index(c)-reduced.index(a))%6
            assert (centered(q[c]-q[a],7)-omit)%7==literal
            checked += 1
    return checked


def build(eqs, bounds, orient=False):
    model = cp_model.CpModel()
    ranks = [model.new_int_var(0,82,f"q{c}") for c in range(N)]
    model.add_all_different(ranks)
    if orient:
        # The alternative orientation is eliminated by global reflection.
        model.add(ranks[26]==0)
        model.add(ranks[57]==ranks[5]+1)
        model.add(ranks[79]<ranks[5])
        model.add(ranks[57]<ranks[63])
    else:
        model.add(ranks[0]==0)
    domains = {tuple(b["labels"]):sorted(centered(v,N) for v in b["residues"]) for b in bounds}
    comparisons, diffs, intervals = {}, {}, {}

    def gt(a,b):
        low,high = sorted((a,b))
        assert a!=b
        if (low,high) not in comparisons:
            flag = model.new_bool_var(f"q{low}_gt_q{high}")
            model.add(ranks[low]>ranks[high]).only_enforce_if(flag)
            model.add(ranks[low]<ranks[high]).only_enforce_if(flag.Not())
            comparisons[low,high] = flag
        flag = comparisons[low,high]
        return flag if a==low else flag.Not()

    def omission(triple):
        a,b,c = triple
        return 0 if a==c else gt(b,a)-gt(b,c)+gt(a,c)

    def diff(a,b):
        if a==b:
            return 0,0,0
        x,y = sorted((a,b))
        if (x,y) not in diffs:
            values = domains.get((x,y),[v for v in range(-41,42) if v])
            value = model.new_int_var_from_domain(cp_model.Domain.from_values(values),f"delta{x}_{y}")
            wrap = model.new_int_var(-1,1,f"turn{x}_{y}")
            model.add(ranks[x]-ranks[y]==value+N*wrap)
            diffs[x,y] = value
            intervals[x,y] = min(values),max(values)
        value = diffs[x,y]
        lo,hi = intervals[x,y]
        return (value,lo,hi) if a==x else (-value,-hi,-lo)

    for a,b in domains:
        diff(a,b)
    nowrap = 0
    for i,eq in enumerate(eqs):
        a,_,c = eq["left"]
        b,_,d = eq["right"]
        end,elo,ehi = diff(c,d)
        start,slo,shi = diff(a,b)
        correction = omission(eq["left"])-omission(eq["right"])
        if elo-shi-1>-N and ehi-slo+1<N:
            model.add(end-start==correction)
            nowrap += 1
        else:
            wrap = model.new_int_var(-1,1,f"tie_wrap{i}")
            model.add(end-start==correction+N*wrap)
    assert not model.validate()
    return model,ranks,dict(direct_integer_ties=nowrap, centered_differences=len(diffs),bounded_differences=len(domains))


def literal(rows,ring,eqs):
    assert sorted(ring)==list(range(N))
    decoded = {}
    for name,row in rows.items():
        for t in range(3,len(row)):
            a,b,c = row[t-2:t+1]
            reduced = [x for x in ring if x!=b]
            j = reduced.index(a)
            u = (reduced.index(c)-j)%82
            assert reduced[(j+u)%82]==c and reduced[(reduced.index(c)-u)%82]==a
            decoded[name,t] = u
    assert len(decoded)==1009 and all(decoded[tuple(e["cells"][0])]==decoded[tuple(e["cells"][1])] for e in eqs)
    return len(set(decoded.values()))


def validate_known(rows,ring,eqs,model,ranks):
    assert literal(rows,ring,eqs)>0
    start = ring.index(0)
    ring = ring[start:]+ring[:start]
    clone = model.clone()
    for position,code in enumerate(ring):
        clone.add(clone.get_int_var_from_proto_index(ranks[code].index)==position)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 5
    status = solver.solve(clone)
    assert status in [cp_model.OPTIMAL,cp_model.FEASIBLE]
    return dict(status=solver.status_name(status),rank=ring,seconds=solver.wall_time)


def solve(label,rows,eqs,model,ranks,details):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = 30
    solver.parameters.random_seed = 927
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    path = HERE/f"{label}.log"
    with path.open("w",encoding="utf8") as log:
        solver.log_callback = lambda line: log.write(line+"\n")
        code = solver.solve(model)
    result = dict(label=label,status=solver.status_name(code),wall=solver.wall_time,
                  branches=solver.num_branches,conflicts=solver.num_conflicts,
                  log_sha256=sha(path),model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest(),**details)
    if code in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        ring = sorted(range(N),key=lambda c:solver.value(ranks[c]))
        support = literal(rows,ring,eqs)
        result.update(ring=ring,input_support=support)
    print(label,result["status"],result["wall"],result["branches"],result["conflicts"],details,flush=True)
    return result


def main():
    target = HERE/"result.json"
    assert not target.exists() and ortools.__version__=="9.15.6755"
    pre = preflight()
    source_path = N927/"sources.json"
    eq_path, bound_path = N929/"result.json", N929/"chain.json"
    sources = read(source_path)
    equations = read(eq_path)["results"]
    bounds = read(bound_path)["outcomes"]
    corpus = ROOT/"data/corpus.json"
    data = read(corpus)
    datasets = [s["rows"] for s in sources]+[data["full"]]
    models, known = [],[]
    for i,(rows,case,bound) in enumerate(zip(datasets,equations,bounds,strict=True)):
        assert sum(map(len,rows.values()))==1036
        eqs = case["equations"]
        assert all(rows[name][t-2:t+1]==tri for e in eqs for (name,t),tri in
                   zip(e["cells"],[e["left"],e["right"]],strict=True))
        model,ranks,details = build(eqs,bound[-1]["restricted"],orient=(i==2))
        if i<2:
            known.append(validate_known(rows,sources[i]["ring"],eqs,model,ranks))
        models.append((rows,eqs,model,ranks,details))
    outcomes = [solve(name,*model) for name,model in zip(["control0","control1","target_joint"],models,strict=True)]
    paths = [corpus,source_path,eq_path,bound_path,HERE/"run.py",HERE/"PLAN.md"]
    target.write_text(json.dumps(dict(outcomes=outcomes,known=known,tiny_checks=pre,
        source_key_hashes=[hashlib.sha256(bytes(s["ring"])).hexdigest() for s in sources],
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),indent=2))


if __name__=="__main__":
    main()
