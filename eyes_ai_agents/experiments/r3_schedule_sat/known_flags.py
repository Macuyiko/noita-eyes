"""Diagnose exact recovery with the true flag schedule supplied."""

import importlib.util
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC = importlib.util.spec_from_file_location("known_flags_audit",HERE/"audit.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)
engine = audit.engine


def full_decode(rows,root,inverse,s):
    out = []
    for row in rows:
        where = {c:i for i,c in enumerate(root)}
        heads = []
        for c in row[1:]:
            h = where[c]
            heads.append(h)
            where = {c:(p-s)%83 if h else inverse[p] for c,p in where.items()}
        out.append(heads)
    return out


def trial(fixture,mask,tag):
    rows,k,s = (fixture[p] for p in ("rows","k","s"))
    assert sum(map(len,rows)) == 1036
    d = fixture["g"].index(0)
    route = defaultdict(int)
    for i,tape in enumerate(fixture["tapes"]):
        for t,head in enumerate(tape,1):
            if head==0:
                route[t] |= 1<<i
    trace = sorted(route.items())
    model,root_slots,inverse = engine.physical_model(rows,trace,k,s,d)
    for c,var in root_slots.items():
        engine.domain(model,var,mask["root"][str(c)])
    for i,var in enumerate(inverse):
        engine.domain(model,var,mask["gamma"][str(i)])
    stat,solver,res = engine.solve(model,tag,60)
    res["key"] = None
    if stat in (engine.cp_model.FEASIBLE,engine.cp_model.OPTIMAL):
        positions = {solver.value(v):c for c,v in root_slots.items()}
        missing = iter(sorted(set(range(83)).difference(positions.values())))
        root = [positions[i] if i in positions else next(missing) for i in range(83)]
        inv = [solver.value(v) for v in inverse]
        assert sorted(root)==sorted(inv)==list(range(83)) and inv[0]==d
        decks = [inv.index(x) for x in range(83)]
        assert audit.checker.physical(rows,trace,tuple(root),decks,s,k)
        decoded = full_decode(rows,root,inv,s)
        res["key"] = dict(root=root,inverse=inv)
        res["heads_match"] = sum(x==y for a,b in zip(decoded,fixture["tapes"],strict=True)
                                 for x,y in zip(a,b,strict=True))
        res["root_exact"] = root==fixture["root"]
        res["trigger_exact"] = decks==fixture["g"]
    res["search_start_s"] = audit.solver_log(res,tag)
    print(tag,res["status"],round(res["elapsed"],3),res["search_start_s"],res["branches"],res.get("heads_match"),flush=True)
    return res


def main():
    source = engine.TRANSPORT/"result.json"
    domain_path = engine.TRANSPORT/"landing.json"
    plants = json.loads(source.read_bytes())["controls"][:2]
    masks = json.loads(domain_path.read_bytes())["cases"]
    found = {}
    for i,fixture in enumerate(plants):
        mask = masks[f"plant{i}"][str(fixture["g"].index(0))]
        found[f"plant{i}"] = trial(fixture,mask,f"known_plant{i}")
    paths = (source,domain_path,Path(__file__),HERE/"audit.py",HERE/"main.py",HERE/"KNOWN_FLAGS_PLAN.md")
    payload = dict(cases=found,hashes={str(p.relative_to(ROOT)):engine.digest(p) for p in paths})
    (HERE/"known_flags.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
