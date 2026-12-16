from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K,SHIFT = 83,39,39


def table(width):
    result = []
    for bits in product((0,1),repeat=width):
        possible = set(range(K))
        literal = list(range(N))
        for bit in bits:
            possible = {(pos+SHIFT)%N for pos in possible}
            literal = literal[-SHIFT:]+literal[:-SHIFT]
            if bit:
                possible = {N+K-1-pos if pos>=K else pos for pos in possible}
                literal[K:] = literal[K:][::-1]
        valid = min(possible)<K
        assert valid==any(label<K for label in literal[:K])
        if valid:
            result.append(bits)
    return result


TABLES = {d:table(d) for d in range(2,9)}


def solve(rows,gap=None):
    model = cp_model.CpModel()
    flips = [[model.new_bool_var("flip") for _ in row[:-1]] for row in rows]
    checks = []
    for panel,row in enumerate(rows):
        prior = {}
        for j,eye in enumerate(row):
            if eye in prior:
                i = prior[eye]
                width = j-i
                assert width>=2
                seq = flips[panel][i:j]
                if width in TABLES:
                    model.add_allowed_assignments(seq,TABLES[width])
                    checks.append((panel,i,j,"table"))
                elif not any((h+SHIFT*width)%N<K for h in range(K)):
                    model.add_bool_or(seq)
                    checks.append((panel,i,j,"nonzero"))
            prior[eye] = j
    if gap is not None:
        # The last read of a span has no subsequent observed state.
        # If a tie reaches it, keep a class bit for that read as well.
        ends = [model.new_bool_var("last") for _ in rows]
        bits = [row+[end] for row,end in zip(flips,ends)]
        for d in range(24):
            x = d+2*(d>=gap)
            a = bits[1][d]
            for b in (bits[1][35+d],bits[0][x],bits[0][30+x]):
                model.add(a==b)
    else:
        bits = flips
    model.minimize(sum(v for row in flips for v in row))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 10
    status = solver.solve(model)
    out = dict(status=solver.status_name(status),checks=len(checks),
               table_checks=sum(c[-1]=="table" for c in checks),
               bound=solver.best_objective_bound,seconds=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        witness = [[solver.value(v) for v in row] for row in bits]
        for p,i,j,kind in checks:
            word = tuple(witness[p][i:j])
            assert word in TABLES[j-i] if kind=="table" else any(word)
        if gap is not None:
            assert all(witness[1][d]==witness[1][35+d]==witness[0][d+2*(d>=gap)]
                       ==witness[0][30+d+2*(d>=gap)] for d in range(24))
        count = sum(sum(w[:len(r)-1]) for w,r in zip(witness,rows))
        assert count==solver.objective_value
        out.update(minimum_candidate=count,witness=witness)
    return out


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    passages = [raw["W1"][40:96],raw["E2"][45:104]]
    cases = {}
    for name,rows,gap in (("passages",[r for r in passages],None),
                           ("gap11",passages,11),("gap12",passages,12),
                           ("full",[r[1:] for r in raw.values()],None)):
        case = solve(rows,gap)
        cases[name] = case
        print(name,{k:v for k,v in case.items() if k!="witness"},flush=True)
    paths = (source,HERE/"FLIP_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"flips_result.json").write_text(json.dumps(dict(cases=cases,hashes=hashes),
                                                 indent=2)+"\n")
