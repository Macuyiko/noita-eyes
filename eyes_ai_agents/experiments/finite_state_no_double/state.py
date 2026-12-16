"""Necessary coloring and state equality under guaranteed no doubles."""
from collections import defaultdict
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import sys

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location("double_graph",HERE/"run.py")
source=module_from_spec(spec)
spec.loader.exec_module(source)
ROOT,OLD=source.ROOT,source.OLD


def solve(rows,g,h):
    node,ids,bad,_=source.layout(rows,g,1)
    if any(a==b for a,b in bad):
        return dict(status="DIAGONAL")
    model=cp_model.CpModel()
    state=[model.new_int_var(0,h-1,f"s{i}") for i in range(len(ids))]
    model.add(state[0]==0)
    for a,b in bad:
        model.add(state[a]!=state[b])
    equal={}
    yes,no=model.new_constant(1),model.new_constant(0)
    def same(a,b):
        p=tuple(sorted((a,b)))
        if a==b:
            return yes
        if p in bad:
            return no
        if p not in equal:
            q=model.new_bool_var(f"eq_{p[0]}_{p[1]}")
            model.add(state[a]==state[b]).only_enforce_if(q)
            model.add(state[a]!=state[b]).only_enforce_if(q.Not())
            equal[p]=q
        return equal[p]
    for group in g:
        for (n,i),(m,j) in combinations(group,2):
            a,b=node[n,i],node[m,j]
            c,d=node[n,i+1],node[m,j+1]
            model.add(same(a,b)==same(c,d))
    by=defaultdict(set)
    for n,r in rows.items():
        for i in range(1,len(r)):
            by[r[i]].add((node[n,i],node[n,i+1]))
    for items in by.values():
        for (a,b),(c,d) in combinations(sorted(items),2):
            model.add_implication(same(a,c),same(b,d))
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=25
    solver.parameters.num_search_workers=2
    result=solver.solve(model)
    out=dict(status=solver.status_name(result),seconds=solver.wall_time,branches=solver.num_branches)
    if result in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        assignment=[solver.value(s) for s in state]
        assert all(assignment[a]!=assignment[b] for a,b in bad)
        out["visits"]={n:[assignment[node[n,i]] for i in range(1,len(r)+1)]
                       for n,r in rows.items()}
    return out


def main():
    data=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(data.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    for name in sys.argv[1:]:
        if name=="plant":
            g=source.ties(windows,11,False)
            r,_=source.plant(rows,g,1)
            cases={6:solve(r,g,6)}
        else:
            gap,trim=map(int,name.split("_"))
            g=source.ties(windows,gap,bool(trim))
            cases={}
            for h in (4,5,6):
                cases[h]=solve(rows,g,h)
                if "visits" in cases[h]:
                    break
        paths=(data,rel,HERE/"STATE_PLAN.md",HERE/"run.py",OLD/"run.py",Path(__file__))
        payload=dict(results=cases,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                          for p in paths})
        (HERE/("state_"+name+".json")).write_text(json.dumps(payload,separators=(",",":"))+"\n")
        print(name,[(h,r["status"]) for h,r in cases.items()],flush=True)


if __name__=="__main__":
    main()
