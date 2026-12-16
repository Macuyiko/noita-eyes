import itertools
import json
import time

from pysat.solvers import Solver

from run import CORPUS, HERE, POLICY, REFIT, graph, instance, physical, read, sha


def solve(g,k,incumbent):
    def var(i,c):
        return i*k+c+1

    n = len(g["pins"])
    assumptions = {var(i,c) for i,c in enumerate(incumbent) if g["pins"][i]<0}
    initial = len(assumptions)
    steps = []
    with Solver(name="cadical195") as solver:
        for i in range(n):
            solver.add_clause([var(i,c) for c in range(k)])
        for a,b in g["edges"]:
            for color in range(k):
                solver.add_clause([-var(a,color),-var(b,color)])
        for i,pin in enumerate(g["pins"]):
            if pin>=0:
                solver.add_clause([var(i,pin)])
        deadline = time.monotonic()+30
        for _ in range(64):
            result = None
            while result is None and time.monotonic()<deadline:
                solver.conf_budget(5000)
                result = solver.solve_limited(assumptions=sorted(assumptions))
            if result:
                model = {x for x in solver.get_model() if x>0}
                colors = []
                for i in range(n):
                    color, = (c for c in range(k) if var(i,c) in model)
                    colors.append(color)
                assert all(colors[a]!=colors[b] for a,b in g["edges"])
                assert all(p<0 or p==c for p,c in zip(g["pins"],colors))
                maps = [[None]*83 for _ in range(k)]
                for a,b,i in g["edge_id"]:
                    maps[colors[i]][a] = b
                return dict(status="SAT",cores=steps,initial=initial,colors=colors,maps=maps,
                            changed=sum(x!=y for x,y in zip(colors,incumbent)),stats=solver.accum_stats())
            if result is None:
                return dict(status="WALL_LIMIT",cores=steps,initial=initial,stats=solver.accum_stats())
            core = solver.get_core()
            if not core:
                return dict(status="UNSAT_UNVERIFIED",cores=steps,initial=initial,stats=solver.accum_stats())
            assert set(core).issubset(assumptions)
            assumptions.difference_update(core)
            steps.append(sorted(core))
        return dict(status="QUERY_LIMIT",cores=steps,initial=initial,stats=solver.accum_stats())


def replay(maps,rows,ties):
    trace = physical(maps,rows,ties)
    for p in maps:
        inv = [p.index(a) for a in range(83)]
        for a,b in itertools.permutations(range(83),2):
            c = p[b] if p[a]==b else p[a]
            assert (inv[b] if inv[c]==b else inv[c])==a
    return trace


def main():
    archived = HERE/"result.json"
    base = read(archived)["cases"]
    full = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    refits = {x["k"]:x["table"] for x in read(REFIT)["cases"] if x["name"].startswith("eyes")}
    cases = []
    for control in base:
        k = control["k"]
        source = control["control"]
        support = [{m[a] for m in source["maps"]} for a in range(83)]
        g = graph(source["rows"],ties,support)
        exact = control["known_colors"]
        near = exact.copy()
        i = next(i for i,v in enumerate(g["pins"]) if v<0)
        near[i] = (near[i]+1)%k
        incumbent = next(r["colors"] for r in control["runs"] if r["seed"]==control["best_seed"])
        record = dict(k=k,checks={})
        for label,colors in (("near",near),("blind",incumbent)):
            start = time.monotonic()
            fit = solve(g,k,colors)
            if fit["status"]=="SAT":
                fit["replay"] = replay(fit["maps"],source["rows"],ties)
            if label=="near":
                assert fit["status"]=="SAT"
            fit["wall"] = time.monotonic()-start
            record["checks"][label] = fit
            print(k,label,fit["status"],len(fit["cores"]),fit.get("changed"),round(fit["wall"],3),flush=True)
        if record["checks"]["blind"]["status"]=="SAT":
            g = graph(full,ties,list(map(set,refits[k])))
            actual = instance(g,k)
            incumbent = next(r["colors"] for r in actual["runs"] if r["seed"]==actual["best_seed"])
            fit = solve(g,k,incumbent)
            if fit["status"]=="SAT":
                fit["replay"] = replay(fit["maps"],full,ties)
            record["actual"] = dict(direct=actual,repair=fit)
            print(k,"eyes",actual["best_score"],fit["status"],len(fit["cores"]),flush=True)
        cases.append(record)
        paths = (archived,HERE/"REPAIR_PLAN.md",HERE/"repair.py")
        (HERE/"repair.json").write_text(json.dumps(dict(cases=cases,hashes={p.name:sha(p) for p in paths}),
                                                   separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
