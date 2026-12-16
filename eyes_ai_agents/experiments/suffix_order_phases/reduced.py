from collections import Counter
from hashlib import sha256
import json

from ortools.sat.python import cp_model
from certificate import add_scaled, here, product, root, term, windows


def constraints(ties, ring, modulus):
    basis = {}

    def add(target, source, scale):
        add_scaled(target, source, scale)
        for k in tuple(target):
            target[k] %= modulus
            if not target[k]:
                del target[k]

    for left, right in ties:
        row = Counter()
        add(row, term(left, ring), 1)
        add(row, term(right, ring), -1)
        while row and min(row)[0] < 2:
            key = min(row)
            if key not in basis:
                basis[key] = row
                break
            prior = basis[key]
            add(row, prior, -row[key] * pow(prior[key], -1, modulus))
        else:
            if row:
                yield row


def solve(ties, ring):
    model = cp_model.CpModel()
    bits = {}
    equations = []
    for modulus in (2, 41):
        for row in constraints(ties, ring, modulus):
            rhs = row.pop((3,), 0)
            centered = {k: v-modulus if 2*v > modulus else v for k,v in row.items()}
            for key in centered:
                if key not in bits:
                    bits[key] = model.new_bool_var(str(key))
            lower = sum(min(0,v) for v in centered.values())
            upper = sum(max(0,v) for v in centered.values())
            wraps = range(-((rhs-lower)//modulus), (upper-rhs)//modulus+1)
            if not wraps:
                return {"status":"INFEASIBLE_RANGE", "equations":len(equations)}
            wrap = model.new_int_var(wraps.start, wraps.stop-1, f"w{len(equations)}")
            model.add(sum(v*bits[k] for k,v in centered.items()) == rhs + modulus*wrap)
            equations.append((modulus, rhs, centered))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 12
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    out = {"status":solver.status_name(status), "equations":len(equations), "seconds":solver.wall_time}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        values = {k:solver.value(bit) for k,bit in bits.items()}
        assert all((sum(values[k]*v for k,v in row.items())-rhs)%m == 0 for m,rhs,row in equations)
        out["bits"] = [[*k, v] for k,v in values.items()]
    return out


results = {}
for gap, trim, ring in product((11, 12), (0, 1), (False, True)):
    ties = [((a,p+d),(b,q+d)) for i,(a,p,b,q,n) in enumerate(windows)
            if not trim or i not in (1,2) for d in range(trim,n)]
    for d in range(trim,24):
        w = d + 2 * (d >= gap)
        ties.extend([(("E2",45+d), cell) for cell in
                     (("E2",80+d),("W1",40+w),("W1",70+w))])
    result = solve(ties, ring)
    results[f"{gap}_{trim}_{int(ring)}"] = result
    print(gap,trim,ring,result["status"],result["equations"],flush=True)
inputs = [root/"data/corpus.json", root/"experiments/marker_policy_dependence/result.json",
          here/"REDUCTION_PLAN.md", here/"certificate.py", here/"reduced.py"]
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in inputs}
(here/"reduced.json").write_text(json.dumps(dict(results=results,hashes=hashes))+"\n")
