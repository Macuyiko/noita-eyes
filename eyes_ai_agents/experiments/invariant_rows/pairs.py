"""SAT formulation using pairwise equivalence and exact row sizes."""
from itertools import combinations
import hashlib
import json
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc
from pysat.formula import CNF, IDPool
from pysat.solvers import Glucose4

from importlib.util import module_from_spec, spec_from_file_location

spec = spec_from_file_location("invariant_rows_run", Path(__file__).with_name("run.py"))
base_module = module_from_spec(spec)
spec.loader.exec_module(base_module)
HERE, ROOT = base_module.HERE, base_module.ROOT
pair_bounds, plant = base_module.pair_bounds, base_module.plant


def decide(maps, bounds, width):
    symbols = range(84)
    pool, cnf = IDPool(), CNF()
    variables = {(a,b): pool.id((a,b)) for a,b in combinations(symbols,2)
                 if bounds.get((a,b),0) <= width}
    for a in symbols:
        neighbors = [v for ab,v in variables.items() if a in ab]
        if len(neighbors) < width-1:
            return dict(status="DEGREE_EXCLUDED",label=a,
                        compatible=[b for b in symbols if b != a and
                                    tuple(sorted((a,b))) in variables])
        cnf.extend(CardEnc.equals(neighbors,bound=width-1,vpool=pool).clauses)

    def force(left, right):
        if left is not None:
            cnf.append([-left] if right is None else [-left,right])

    for a,b,c in combinations(symbols,3):
        edges = [variables.get(ab) for ab in ((a,b),(a,c),(b,c))]
        for i, other in enumerate(edges):
            left,right = edges[(i+1)%3],edges[(i+2)%3]
            if left is not None and right is not None:
                cnf.append([-left,-right] if other is None else [-left,-right,other])
    for edges in maps:
        for (a,b),(c,d) in combinations(edges,2):
            left = variables.get(tuple(sorted((a,c))))
            right = variables.get(tuple(sorted((b,d))))
            if left != right:
                force(left,right)
                force(right,left)

    start = perf_counter()
    with Glucose4(bootstrap_with=cnf.clauses) as solver:
        solver.conf_budget(30000)
        state = solver.solve_limited()
        status = {True:"SAT", False:"UNSAT", None:"UNKNOWN"}[state]
        result = dict(status=status, seconds=perf_counter()-start,clauses=len(cnf.clauses),
                      conflicts=solver.accum_stats()["conflicts"])
        if state:
            yes = set(solver.get_model())
            block = [-1]*84
            rows = []
            for a in symbols:
                if block[a] >= 0:
                    continue
                row = [a]+[b for b in range(a+1,84) if variables.get((a,b)) in yes]
                assert len(row) == width and all(block[b] < 0 for b in row)
                for b in row:
                    block[b] = len(rows)
                rows.append(row)
            result["block"] = block
    return result


def main():
    source = ROOT/"experiments/projective_eye_maps/result.json"
    base = ROOT/"data/corpus.json"
    assert sum(map(len,json.loads(base.read_bytes())["full"].values())) == 1036
    data = json.loads(source.read_bytes())["results"]
    reg = data["registered"]["maps"]
    positive = plant([len(m) for m in reg+data["caboose11"]["maps"][1:]])
    cases = {"positive":(positive,[4]),"negative":([[(i,(i+1)%83) for i in range(83)]],[4])}
    for gap in (11,12):
        full = reg+data[f"caboose{gap}"]["maps"]
        for drop in (None,1,2):
            name = f"joint{gap}" + ("" if drop is None else f"_drop{drop}")
            cases[name] = ([m for i,m in enumerate(full) if i not in (4,drop)],[2,3,4,6,7])
    out = {}
    for name,(maps,widths) in cases.items():
        bounds = pair_bounds(maps,83)
        out[name] = dict(maps=maps,sizes={})
        for width in widths:
            res = decide(maps,bounds,width)
            out[name]["sizes"][str(width)] = res
            print(name,width,res["status"],res.get("conflicts"),flush=True)
    paths = (base,source,HERE/"PAIR_PLAN.md",HERE/"run.py",Path(__file__),
             ROOT/"experiments/product_action/run.py")
    payload = dict(cases=out,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                    for p in paths})
    (HERE/"pairs_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__ == "__main__":
    main()
