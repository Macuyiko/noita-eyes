import itertools
import json
import runpy
import time
from collections import defaultdict
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"landing_skip_order_four"
helpers = runpy.run_path(str(PRIOR/"run.py"))
CORPUS, POLICY, Partition, closure, inspect, literal_data, map_bits, read, selector, sha = (
    helpers[k] for k in ("CORPUS","POLICY","Partition","closure","inspect","literal_data",
                         "map_bits","read","selector","sha")
)
LABELS = range(83)


def observations(rows,skips):
    bits = {}
    for location,trip in literal_data(rows).items():
        a,b,c = trip
        mode = (location in skips)!=(a==c)
        assert bits.setdefault(selector(a,b,c),mode)==mode
    return bits


def anchored(groups,bits):
    bad, active = inspect([([i],g) for i,g in enumerate(groups)],bits)
    assert not bad
    maps = [dict(edges) for _,edges in active]
    edge_owner = {(a,b):i for i,p in enumerate(maps) for a,b in p.items()}
    assert len(edge_owner)==sum(map(len,maps))
    fixed = bits.copy()
    for p in maps:
        for var,value in map_bits(p):
            assert fixed.setdefault(var,value)==value
    return maps,edge_owner,fixed


def open_paths(maps):
    paths = []
    one = 0
    for i,p in enumerate(maps):
        for a in sorted(set(p)-set(p.values())):
            b = p[a]
            if b in p:
                c = p[b]
                assert c not in p
                paths.append((i,a,b,c))
            else:
                one += 1
    return paths,one


def adequate(paths,proposals,maps,owner,fixed):
    pending = []
    for j,d in proposals:
        i,a,b,c = paths[j]
        if d in (a,b,c):
            return {j}
        pending.append(({j},{i},[(c,d),(d,a)]))
    while pending:
        join = Partition(range(len(pending)))
        already = {}
        wrapped = []
        bits = {i:(value,set()) for i,value in fixed.items()}
        changed = False
        for j,(selectors,classes,edges) in enumerate(pending):
            combined = closure([*edges,*((a,b) for i in classes for a,b in maps[i].items())])
            if combined is None:
                return selectors
            reach = classes | {owner[a,b] for a,b in combined.items() if (a,b) in owner}
            changed |= reach!=classes
            for i in reach:
                join.merge(already.setdefault(("component",i),j),j)
            for edge in combined.items():
                join.merge(already.setdefault(("first",edge),j),j)
            for var,value in map_bits(combined):
                previous,reason = bits.setdefault(var,(value,selectors))
                if previous!=value:
                    return selectors | reason
            wrapped.append((selectors,reach,list(combined.items())))
        fused = defaultdict(lambda:(set(),set(),[]))
        for j,(sel,old,edges) in enumerate(wrapped):
            other,levels,known = fused[join.find(j)]
            other.update(sel)
            levels.update(old)
            known.extend(edges)
        if not changed and len(fused)==len(pending):
            return None
        pending = list(fused.values())
    return None


def solve(paths,domains,maps,owner,fixed):
    if not all(domains):
        return dict(status="EMPTY_DOMAIN",proposals=0,cuts=[])
    by_var = {}
    choices = {}
    clauses = []
    for i,options in enumerate(domains):
        positions = []
        for d in options:
            var = len(by_var)+1
            by_var[var] = (i,d)
            choices[i,d] = var
            positions.append(var)
        clauses.append(positions)
        clauses.extend([-x,-y] for x,y in itertools.combinations(positions,2))
    if not paths:
        return dict(status="JOINT_PASS",chosen=[],proposals=1,cuts=[])
    deadline = time.monotonic()+30
    cuts = []
    with Solver(name="glucose4",bootstrap_with=clauses) as solver:
        for i in range(256):
            found = None
            while found is None and time.monotonic()<deadline:
                solver.conf_budget(5000)
                found = solver.solve_limited()
            if found is None:
                return dict(status="WALL_LIMIT",proposals=i,cuts=cuts)
            if not found:
                return dict(status="UNSAT_UNVERIFIED",proposals=i,cuts=cuts)
            selected = sorted(by_var[v] for v in solver.get_model() if v in by_var)
            assert [j for j,d in selected]==list(range(len(paths)))
            error = adequate(paths,selected,maps,owner,fixed)
            if not error:
                return dict(status="JOINT_PASS",chosen=selected,proposals=i+1,cuts=cuts)
            bad = [item for item in selected if item[0] in error]
            assert bad and adequate(paths,bad,maps,owner,fixed)
            cuts.append(bad)
            solver.add_clause([-choices[j,d] for j,d in bad])
    return dict(status="PROPOSAL_LIMIT",proposals=256,cuts=cuts)


def evaluate(group,trace,skips,plant):
    maps,owner,fixed = anchored(group,observations(trace,skips))
    paths,one = open_paths(maps)
    domains = [[d for d in LABELS if adequate(paths,[(j,d)],maps,owner,fixed) is None]
               for j,path in enumerate(paths)]
    known = []
    if plant:
        for j,(i,a,b,c) in enumerate(paths):
            code, = (perm for perm in plant["known"] if all(perm[x]==y for x,y in maps[i].items()))
            known.append((j,code[c]))
            assert code[code[c]]==a and code[c] in domains[j]
        assert adequate(paths,known,maps,owner,fixed) is None
    result = solve(paths,domains,maps,owner,fixed)
    if plant:
        assert result["status"]=="JOINT_PASS"
    return dict(one_edge_paths=one,paths=paths,domains=domains,known_choices=known,
                skip_cells=sorted(skips),**result)


def inputs():
    frozen = read(PRIOR/"result.json")
    minima = read(PRIOR/"minima.json")
    for plant,model in zip(frozen["controls"],frozen["cases"][:2],strict=True):
        rows = plant["rows"]
        skips = {cell for (cell,(a,b,_)),u in zip(literal_data(rows).items(),plant["inputs"],strict=True)
                 if plant["known"][u][a]==b}
        yield model["tag"],model["groups"],rows,skips,plant
    full = read(CORPUS)["full"]
    for model,minimum in zip(frozen["cases"][-2:],minima["cases"],strict=True):
        best, = (m for m in minimum["survivors"] if len(m["skips"])==minimum["minimum"])
        yield model["tag"],model["groups"],full,set(map(tuple,best["skips"])),None


def main():
    results = []
    for name,groups,rows,skips,plant in inputs():
        start = time.monotonic()
        result = evaluate(groups,rows,skips,plant)
        lengths = list(map(len,result["domains"]))
        print(name,len(lengths),min(lengths,default=None),max(lengths,default=None),
              result["one_edge_paths"],result["status"],len(result["cuts"]),flush=True)
        results.append(dict(name=name,wall=time.monotonic()-start,**result))
    paths = (PRIOR/"result.json",PRIOR/"minima.json",PRIOR/"run.py",CORPUS,POLICY,
             HERE/"PLAN.md",Path(__file__))
    with (HERE/"result.json").open("x",encoding="utf-8") as out:
        json.dump(dict(cases=results,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),
                  out,separators=(",",":"))


if __name__=="__main__":
    main()
