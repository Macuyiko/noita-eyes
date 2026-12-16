"""Minimize the number of input-code output inventories."""
from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model
from run import HERE,ROOT,ties


def pack(rows,groups,h):
    raw={frozenset(rows[n][i] for n,i in g) for g in groups}
    raw|={frozenset([x]) for x in range(83)}
    largest=sorted((a for a in raw if not any(a<b for b in raw)),key=lambda a:tuple(sorted(a)))
    forced=[sum(1<<x for x in a) for a in largest if len(a)==h]
    needs=[sum(1<<x for x in a) for a in largest if len(a)<h]
    options={0}
    for a in needs:
        options.update(b|a for b in list(options) if (b|a).bit_count()<=h)
        if len(options)>500000:
            return dict(status="ENUMERATION_CAP")
    cover={}
    for b in sorted(options):
        hit=tuple(i for i,a in enumerate(needs) if a&b==a)
        if hit:
            cover.setdefault(hit,b)
    model=cp_model.CpModel()
    chosen=[model.new_bool_var(f"x{i}") for i in range(len(cover))]
    buckets=[[] for _ in needs]
    for c,hit in zip(chosen,cover):
        for i in hit:
            buckets[i].append(c)
    for g in buckets:
        model.add_bool_or(g)
    model.minimize(sum(chosen))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=2
    solver.parameters.max_time_in_seconds=10
    status=solver.solve(model)
    out=dict(status=solver.status_name(status),options=len(cover),
             bound=len(forced)+int(solver.best_objective_bound))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        selected=forced+[b for c,b in zip(chosen,cover.values()) if solver.value(c)]
        sets=[{x for x in range(83) if b>>x&1} for b in selected]
        assert all(len(a)<=h for a in sets)
        assert all(any(a<=b for b in sets) for a in raw)
        out.update(size=len(sets),cover=[sorted(a) for a in sets])
    return out


def main():
    src=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    output={}
    for gap in (11,12):
        for trim in (0,1):
            g=ties(windows,gap,bool(trim))
            for h in (4,5):
                r=pack(rows,g,h)
                output[f"{gap}_{trim}_{h}"]=r
                print(gap,trim,h,{k:v for k,v in r.items() if k!="cover"},flush=True)
    paths=(src,coords,HERE/"PACK_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                         for p in paths})
    (HERE/"pack_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
