"""Exact graph bounds for previous-eye class state."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from ortools.sat.python import cp_model
from state import HERE,ROOT,OLD,source


def quotient(rows,groups):
    parent=list(range(83))
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    separated={tuple(sorted((a,b))) for r in rows.values() for a,b in zip(r[1:],r[2:])}
    causes={}
    for group in groups:
        for (a,i),(b,j) in combinations(group,2):
            u,v=rows[a][i],rows[b][j]
            x,y=rows[a][i-1],rows[b][j-1]
            if u==v:
                parent[root(y)]=root(x)
            else:
                separated.add(tuple(sorted((x,y))))
                separated.add(tuple(sorted((u,v))))
                if x==y:
                    causes[x]=[a,i,b,j,u,v]
    node=[root(i) for i in range(83)]
    edges={tuple(sorted((node[x],node[y]))) for x,y in separated}
    return node,edges,causes


def color(node,edges,h):
    model=cp_model.CpModel()
    neighbors={a:set() for a in set(node)}
    for a,b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    order=sorted(neighbors,key=lambda a:(-len(neighbors[a]),a))
    shade={a:model.new_int_var(0,min(i,h-1),f"c{a}") for i,a in enumerate(order)}
    for a,b in edges:
        model.add(shade[a]!=shade[b])
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=10
    solver.parameters.num_search_workers=2
    result=solver.solve(model)
    out=dict(status=solver.status_name(result),seconds=solver.wall_time)
    if result in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        out["class"]=[solver.value(shade[a]) for a in node]
        assert all(out["class"][a]!=out["class"][b] for a,b in edges)
    return out


def main():
    corpus=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(rel.read_bytes())["maximal"]
    output={}
    for gap in (11,12):
        for trim in (False,True):
            node,edges,causes=quotient(rows,source.ties(windows,gap,trim))
            diagonal=[a for a,b in edges if a==b]
            entry=dict(classes=len(set(node)),edges=len(edges),diagonal=diagonal,causes=causes,tests={})
            if not diagonal:
                for h in range(4,13):
                    entry["tests"][h]=color(node,edges,h)
                    if "class" in entry["tests"][h]:
                        break
            output[f"{gap}_{int(trim)}"]=entry
            print(gap,trim,len(set(node)),len(edges),diagonal,
                  [(h,r["status"]) for h,r in entry["tests"].items()],flush=True)
    paths=(corpus,rel,HERE/"VISIBLE_PLAN.md",HERE/"run.py",HERE/"state.py",OLD/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"visible.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
