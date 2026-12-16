"""Localize the width-27 target contradiction using nested exact prefixes."""

import hashlib
import json
from pathlib import Path

from audit import check_keys
from run import HERE, ROOT, cp_model, decrypt, digest
from tail import extend


def main():
    previous = HERE/"result.json"
    receipt = json.loads(previous.read_bytes())
    case = receipt["cases"]["eyes27"]["case"]
    n,k,s,rows,desc = (case[v] for v in ("n","k","s","rows","schedule"))
    values = []
    for extra in range(1,8):
        tag = f"boundary_{extra}"
        model,lookup,gamma = extend(rows,n,k,s,desc,extra)
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 16
        solver.parameters.max_time_in_seconds = 12
        solver.parameters.random_seed = 1169
        solver.parameters.log_to_stdout = False
        solver.parameters.log_search_progress = True
        log = HERE/f"{tag}.log"
        with log.open("w",encoding="utf-8") as stream:
            solver.log_callback = stream.write
            status = solver.solve(model)
        out = dict(status=solver.status_name(status),key=None,wall=solver.wall_time,
                   branches=solver.num_branches,log_sha256=digest(log))
        if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            locations = {solver.value(v):c for (h,c),v in lookup.items() if not h}
            left = iter(sorted(set(range(n)).difference(locations.values())))
            root = [locations[i] if i in locations else next(left) for i in range(n)]
            inv = [solver.value(v) for v in gamma]
            key = dict(root=root,gamma=inv)
            out.update(key=key,decoded=decrypt(rows,root,inv,s,k),
                       freeze_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
        values.append(dict(extra=extra,result=out,audit=check_keys(case,out,tag,extra)))
        print(extra,out["status"],round(out["wall"],3),flush=True)
        if status == cp_model.INFEASIBLE:
            break
    sources = (previous,HERE/"tail.json",HERE/"tail.py",HERE/"audit.py",Path(__file__),HERE/"BOUNDARY_PLAN.md")
    out = dict(probes=values,hashes={str(p.relative_to(ROOT)):digest(p) for p in sources})
    (HERE/"boundary.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
