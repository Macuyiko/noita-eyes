from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
from time import perf_counter

from pysat.solvers import Glucose4

here = Path(__file__).resolve().parent
root = here.parents[1]
# Reuse the independent formula builder, including its baseline cross-check.
audit = runpy.run_path(str(here/"unrestricted_audit.py"))
build = audit["formula_for"]
seeds = sorted(audit["main"]["results"])
results = {}
for early in (4,6):
    cases = {}
    for name in seeds:
        seed = tuple(map(int,name.strip("()").split(",")))
        start = perf_counter()
        cnf = build(seed,[d for d in range(7) if d!=early])
        with Glucose4(bootstrap_with=cnf.clauses) as solver:
            solver.conf_budget(8_000)
            verdict = solver.solve_limited()
            status = "SAT" if verdict is True else "UNSAT" if verdict is False else "UNKNOWN"
            cases[name] = dict(status=status,seconds=perf_counter()-start,
                               conflicts=solver.accum_stats()["conflicts"])
        print(early,name,status,flush=True)
    print(early,dict(Counter(c["status"] for c in cases.values())),flush=True)
    results[early] = cases
paths = (root/"data/corpus.json",here/"unrestricted_bridge_result.json",
         here/"unrestricted_audit.py",here/"TWO_REPAIR_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"two_repair_sat_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                           indent=2)+"\n")
