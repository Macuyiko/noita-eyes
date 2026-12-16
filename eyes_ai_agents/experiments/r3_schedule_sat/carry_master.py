"""Put the long-lag echo clauses into a first-round synthetic master."""

import importlib.util
import json
from collections import defaultdict
from pathlib import Path

from carry import rules, violated


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC = importlib.util.spec_from_file_location("carry_master_audit",HERE/"audit.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)
engine = audit.engine


def run(fixture,archived,local,name):
    rows,k,s = (fixture[r] for r in ("rows","k","s"))
    d = fixture["g"].index(0)
    initial = engine.get_rules(rows,k,s,False,archived["rules"],local["local"])
    constraints = engine.join(engine.add_orbits(initial,engine.rules_for(rows),k),engine.unlikely(83,k,s,rows),k)
    model,flags,_,edges = engine.make_master(rows,k,s,1<<d,constraints)
    named = {proto.name:i for i,proto in enumerate(model.proto.variables) if proto.name.startswith("shared_")}
    lifted = list(rules(rows,k,s,83))
    for p,q,t,u,a,b in lifted:
        index = named[f"shared_{max(p,q)}_{min(p,q)}_{t}"]
        shared = model.get_bool_var_from_proto_index(index)
        clause = [shared.negated(),flags[p][t].negated() if a else flags[p][t],
                  flags[q][u].negated() if b else flags[q][u],*flags[q][t:u]]
        model.add_bool_or(clause)
    tag = f"carry_{name}"
    state,solver,receipt = engine.solve(model,tag,20)
    receipt.update(clauses=len(lifted),edges=edges,search_start_s=audit.solver_log(receipt,tag))
    if state in (engine.cp_model.OPTIMAL,engine.cp_model.FEASIBLE):
        combined = defaultdict(int)
        for p,path in enumerate(flags):
            for t,v in enumerate(path[1:],1):
                if solver.value(v):
                    combined[t] |= 1<<p
        route = sorted(combined.items())
        assert not violated(rows,route,lifted)
        plan = audit.per_panel(rows,route,83,k,s,d)
        receipt.update(route=route,triggers=sum(map(len,plan)),bound=solver.best_objective_bound,
                       hits=sum(sum(fixture["tapes"][p][t-1]==0 for t in f) for p,f in enumerate(plan)))
        if engine.projected(rows,route,k,s,d):
            receipt["rule"] = engine.shrink(rows,route,k,s,d)
            audit.validate_cuts(rows,receipt["rule"],k,s)
        else:
            receipt["projected_survivor"] = True
    print(name,receipt["status"],round(receipt["elapsed"],3),receipt["search_start_s"],receipt.get("triggers"),
          receipt.get("hits"),receipt.get("rule"),flush=True)
    return receipt


def main():
    src = engine.TRANSPORT/"result.json"
    known = json.loads(src.read_bytes())["controls"][:2]
    archived,local = (json.loads((engine.ONLINE/p).read_bytes()) for p in ("learned.json","local.json"))
    outcome = {f"plant{i}":run(f,archived,local,f"plant{i}") for i,f in enumerate(known)}
    deps = (src,engine.ONLINE/"learned.json",engine.ONLINE/"local.json",Path(__file__),HERE/"main.py",HERE/"audit.py",
            HERE/"carry.py",HERE/"carry.json",HERE/"CARRY_MASTER_PLAN.md")
    payload = dict(cases=outcome,hashes={str(p.relative_to(ROOT)):engine.digest(p) for p in deps})
    (HERE/"carry_master.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
