"""Route all panels through shared variable transitions for a fixed output domain."""
from collections import defaultdict
from itertools import combinations
from pysat.formula import IDPool
from pysat.solvers import Solver
from rare_state_e2_refit import here, source, charts, rows, eye
import hashlib, json
from pathlib import Path

def solve(item, tie, width=None):
    names = list(rows)
    root = item["table"]["root"]
    pool = IDPool()
    domain = [{s for s,row in enumerate(item["table"]["table"]) if str(c) in row} for c in range(83)]
    dest = [set(range(6))-d for d in domain]
    def x(n,i,s):
        return pool.id((n,i,s))
    with Solver(name="cadical195") as sat:
        def one(lits):
            sat.add_clause(lits)
            for a,b in combinations(lits,2):
                sat.add_clause([-a,-b])
        for c in range(83):
            for s in domain[c]:
                one([pool.id((c,s,t)) for t in dest[c]])
        opts = {}
        for n,row in rows.items():
            for i in range(len(row)+1):
                choices = ({root} if i==0 else dest[row[i-1]]) & (domain[row[i]] if i<len(row) else set(range(6)))
                opts[n,i] = choices
                one([x(n,i,s) for s in choices])
            for i,c in enumerate(row):
                for s in opts[n,i]:
                    for t in dest[c]:
                        clause = [-x(n,i,s),-pool.id((c,s,t))]
                        if t in opts[n,i+1]:
                            clause.append(x(n,i+1,t))
                        sat.add_clause(clause)
        if width is not None:
            from pysat.card import CardEnc
            incoming = defaultdict(set)
            outgoing = defaultdict(set)
            landed = defaultdict(set)
            for n,row in rows.items():
                for j,c in enumerate(row):
                    for s in opts[n,j]:
                        for t in opts[n,j+1]:
                            e = pool.id(("used",s,c,t))
                            y = pool.id(("land",c,t))
                            sat.add_clause([-x(n,j,s),-x(n,j+1,t),e])
                            sat.add_clause([-e,y])
                            incoming[t].add(e)
                            outgoing[s].add(e)
                            landed[t].add(y)
            for s in range(6):
                for ids,cap in ((incoming[s],width),(outgoing[s],width),(landed[s],83-width)):
                    if len(ids)>cap:
                        sat.append_formula(CardEnc.atmost(sorted(ids),cap,vpool=pool,encoding=2).clauses)
        if tie:
            for j in range(33):
                for s in opts["E2",39+j] & opts["E2",74+j]:
                    sat.add_clause([-x("E2",39+j,s),-x("E2",74+j,s)])
        for attempt in range(500):
            if not sat.solve():
                return dict(status="UNSAT",refinements=attempt)
            model = set(sat.get_model())
            paths = {n:[next(s for s in opts[n,i] if x(n,i,s) in model)
                        for i in range(len(row)+1)] for n,row in rows.items()}
            if not tie:
                return dict(status="SAT")
            path = paths["E2"]
            edges = list(zip(path,eye,path[1:]))
            graph = defaultdict(list)
            for i in range(32):
                a,b = edges[39+i],edges[74+i]
                graph[a].append((b,i))
                graph[b].append((a,i))
            cuts = set()
            for first in graph:
                todo = [(first,())]
                seen = {first}
                for node,route in todo:
                    if first!=node and (first[0]==node[0] or first[2]==node[2]):
                        idx = {base+j+h for j in route for base in (39,74) for h in (0,1)}
                        cuts.add(tuple(sorted(-x("E2",j,path[j]) for j in idx)))
                        continue
                    for nxt,j in graph[node]:
                        if nxt not in seen:
                            seen.add(nxt)
                            todo.append((nxt,route+(j,)))
            if not cuts:
                # Bound any total alphabet using edges that the nine panels force.
                forced = []
                used = {(s,c,t) for n,row in rows.items()
                        for s,c,t in zip(paths[n],row,paths[n][1:])}
                for s,c,t in sorted(used):
                    gate = pool.id(("avoid",s,c,t))
                    for n,row in rows.items():
                        for j,v in enumerate(row):
                            if v==c and s in opts[n,j] and t in opts[n,j+1]:
                                sat.add_clause([-gate,-x(n,j,s),-x(n,j+1,t)])
                    if not sat.solve(assumptions=[gate]):
                        forced.append((s,c,t))
                    sat.add_clause([-gate])
                lower = max(max(sum(edge[i]==s for edge in forced)
                                for i in (0,2)) for s in range(6))
                upper = min(83-len({c for _,c,t in forced if t==s}) for s in range(6))
                return dict(status="SAT-partial",paths=paths,forced=forced,lower=lower,upper=upper)
            for cut in cuts:
                sat.add_clause(cut)
    return dict(status="UNKNOWN")

if __name__=="__main__":
    res = []
    for item in json.loads(charts.read_bytes())["results"]:
        assert solve(item,False)["status"]=="SAT"
        r = solve(item,True)
        if "lower" in r:
            r["capacity_tests"]={k:solve(item,True,k) for k in range(r["lower"],r["upper"]+1)}
        res.append(dict(index=item["index"],**r))
    out=dict(results=res,coords="all nine full raw0, all exposed, shared reset",
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                     (charts,source,Path(__file__),here/"rare_state_e2_refit.py")})
    (here/"rare_state_e2_domains.json").write_text(json.dumps(out,indent=2))
    print([(r["index"],r["status"]) for r in res])



