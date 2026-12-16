import hashlib
import json
import runpy
from pathlib import Path

import ortools
from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent / "suffix_ring_arc_channels/run.py"
P = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="ascii")


def load(path):
    return json.loads(path.read_bytes())


def eliminate(pairs, active):
    column = {x:i for i,x in enumerate(active)}
    n, m = len(active), len(pairs)
    original = []
    for i,(left,right) in enumerate(pairs):
        coeff = [0]*n
        for triple, sign in [(left,1),(right,-1)]:
            a,_,c = triple
            coeff[column[a]] -= sign
            coeff[column[c]] += sign
        original.append([x%P for x in coeff] + [int(i==j) for j in range(m)])
    table = [row[:] for row in original]
    undo = []
    pivots = []
    for c in range(n):
        k = len(pivots)
        pivot = next((i for i in range(k,m) if table[i][c]),None)
        if pivot is None:
            continue
        table[k],table[pivot] = table[pivot],table[k]
        undo.append(("swap",k,pivot,0))
        coefficient = table[k][c]
        table[k] = [v*pow(coefficient,-1,P)%P for v in table[k]]
        undo.append(("scale",k,0,coefficient))
        for i in range(m):
            q = table[i][c]
            if q and i!=k:
                table[i] = [(a-q*b)%P for a,b in zip(table[i],table[k],strict=True)]
                undo.append(("add",i,k,q))
        pivots.append(c)
    restored = [row[:] for row in table]
    for operation,i,j,q in reversed(undo):
        if operation=="swap":
            restored[i],restored[j] = restored[j],restored[i]
        elif operation=="scale":
            restored[i] = [a*q%P for a in restored[i]]
        else:
            restored[i] = [(a+q*b)%P for a,b in zip(restored[i],restored[j],strict=True)]
    assert restored == original
    assert all(not any(row[:n]) for row in table[len(pivots):])
    return table,pivots


def centered(x):
    return (x+41)%P-41


def build(pairs):
    active = sorted({s for pair in pairs for word in pair for s in word})
    n = len(active)
    table,pivots = eliminate(pairs,active)
    model = cp_model.CpModel()
    q = [model.new_int_var(0,82,f"q_{x}") for x in active]
    q_for = dict(zip(active,q,strict=True))
    model.add_all_different(q)
    model.add(q[0]==0)
    corrections = [model.new_int_var(-1,1,f"d_{i}") for i in range(len(pairs))]
    comparisons = {}
    omission = {}

    def lt(a,b):
        x,y = sorted((a,b))
        assert x!=y
        if (x,y) not in comparisons:
            flag = model.new_bool_var(f"lt_{x}_{y}")
            model.add(q_for[x]<q_for[y]).only_enforce_if(flag)
            model.add(q_for[x]>q_for[y]).only_enforce_if(~flag)
            comparisons[x,y] = flag
        flag = comparisons[x,y]
        return flag if x==a else ~flag

    def skip(triple):
        a,b,c = triple
        if a==c:
            return 0
        if triple not in omission:
            flag = model.new_bool_var(f"omit_{a}_{b}_{c}")
            model.add(flag==lt(a,b)-lt(c,b)+lt(c,a))
            omission[triple] = flag
        return omission[triple]

    for d,(left,right) in zip(corrections,pairs,strict=True):
        model.add(d==skip(left)-skip(right))
    integer_rows = 0
    for i,row in enumerate(table):
        rank_coeff = [centered(a) for a in row[:n]]
        rhs_coeff = [centered(a) for a in row[n:]]
        bound = sum(map(abs,rhs_coeff))
        lo = sum(min(0,c*82) for c in rank_coeff)-bound
        hi = sum(max(0,c*82) for c in rank_coeff)+bound
        expression = (cp_model.LinearExpr.weighted_sum(q,rank_coeff)
                      - cp_model.LinearExpr.weighted_sum(corrections,rhs_coeff))
        if lo > -P and hi < P:
            model.add(expression==0)
            integer_rows += 1
        else:
            turn = model.new_int_var(-((-lo)//P),hi//P,f"turn_{i}")
            model.add(expression==P*turn)
    model.add_decision_strategy(corrections,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
    assert not model.validate()
    return model,q_for,corrections,dict(rank=len(pivots),active=n,integer_rows=integer_rows,
        correction_only_rows=len(pairs)-len(pivots), comparisons=len(comparisons),
        count_omit_bits=len(omission), transform_sha256=sha(json.dumps(table).encode()))


def solver(workers,limit):
    out = cp_model.CpSolver()
    out.parameters.num_search_workers = workers
    out.parameters.max_time_in_seconds = limit
    out.parameters.random_seed = 940
    return out


def gaps(ring, pairs):
    ranks = {x:j for j,x in enumerate(ring)}

    def skip(triple):
        a,b,c = map(ranks.__getitem__,triple)
        return int(0<(b-a)%P<(c-a)%P)

    return [skip(l)-skip(r) for l,r in pairs]


def attempt(label, model, q, corrections, pairs, rows, eqs, truth, limit, known, old):
    used = model.clone()
    if known:
        values = gaps(truth,pairs)
        for d,value in zip(corrections[:known],values[:known],strict=True):
            used.add(used.get_int_var_from_proto_index(d.index)==value)
    out = solver(16,limit)
    out.parameters.log_search_progress = True
    out.parameters.log_to_stdout = False
    log = HERE/f"{label}.log"
    with log.open("w",encoding="ascii") as handle:
        out.log_callback = lambda line:handle.write(line+"\n")
        status = out.solve(used)
    record = dict(label=label, status=out.status_name(status), wall=out.wall_time,
        branches=out.num_branches, conflicts=out.num_conflicts, supplied=known,
        log_sha256=sha(log.read_bytes()), model_sha256=sha(str(used.proto).encode()))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        slots = {out.value(r):c for c,r in q.items()}
        assert len(slots)==len(q)
        other = iter(sorted(set(range(P))-q.keys()))
        ring = [slots[i] if i in slots else next(other) for i in range(P)]
        recovered = gaps(ring,pairs)
        assert recovered==[out.value(d) for d in corrections]
        record.update(ring=ring, ring_sha256=sha(bytes(ring)), returned_omissions=recovered,
                      input_support=old["replay"](rows,ring,eqs))
        if truth:
            expected = old["normalized"](truth,min(q))
            actual = {c:j for j,c in enumerate(ring)}
            matches = [sum(actual[c]==j for j,c in enumerate(candidate) if c in q)
                       for candidate in [expected,expected[:1]+expected[:0:-1]]]
            record["active_positions_agree"]=max(matches)
    print(label,record["status"],round(record["wall"],3),record.get("active_positions_agree"),flush=True)
    return record


def main():
    old = runpy.run_path(str(OLD))
    corpus,source,policy = (old[k] for k in ("CORPUS","SOURCE","POLICY"))
    plants = load(source)
    eqs = load(policy)["retained"]
    assert [sum(e["policy"]==k for e in eqs) for k in range(3)] == [30,31,32]
    inputs = [p["rows"] for p in plants] + [load(corpus)["full"]]
    result = HERE/"result.json"
    assert not result.exists() and ortools.__version__=="9.15.6755"
    hashes = [corpus,source,policy,OLD,Path(__file__).resolve(),HERE/"PLAN.md"]
    report = dict(hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in hashes},
                  preflight=[],outcomes=[])
    cases = []
    for i,rows in enumerate(inputs):
        assert sum(map(len,rows.values()))==1036
        pairs = [tuple(tuple(rows[p][j-2:j+1]) for p,j in e["cells"]) for e in eqs]
        model,q,corrections,record = build(pairs)
        key = plants[i]["ring"] if i<2 else None
        if key:
            clone = model.clone()
            for j,c in enumerate(old["normalized"](key,min(q))):
                if c in q:
                    clone.add(clone.get_int_var_from_proto_index(q[c].index)==j)
            check = solver(1,5)
            status = check.solve(clone)
            assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
            assert gaps(key,pairs)==[check.value(d) for d in corrections]
            record.update(pinned=check.status_name(status), key_sha256=sha(bytes(key)),
                          input_support=old["replay"](rows,key,eqs))
        report["preflight"].append(record)
        cases.append((model,q,corrections,pairs,rows,eqs,key))
    save(result,report)
    for i in range(2):
        report["outcomes"].append(attempt(f"control{i}",*cases[i],20,0,old))
        save(result,report)
    if all("ring" in r for r in report["outcomes"]):
        report["outcomes"].append(attempt("eyes",*cases[2],30,0,old))
        save(result,report)
    else:
        report["outcomes"].append(dict(label="eyes",status="NOT_RUN_CONTROL_GATE"))
        save(result,report)
        for i in range(2):
            report["outcomes"].append(attempt(f"oracle{i}",*cases[i],15,62,old))
            save(result,report)


if __name__ == "__main__":
    main()
