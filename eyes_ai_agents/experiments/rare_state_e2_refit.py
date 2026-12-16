"""Change E2's hidden state path while keeping the other panels' paths fixed."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import json
from pysat.solvers import Solver

here = Path(__file__).resolve().parent
source = here.parent / "data/corpus.json"
charts = here / "rare_state_balance.json"
rows = json.loads(source.read_bytes())["full"]
eye = rows["E2"]
def var(i,s):
    return 6*i+s+1

def fit(item, ties, anchors=None, domains_only=False):
    fixed = {}
    starts = defaultdict(set)
    ends = defaultdict(set)
    root = item["table"]["root"]
    for name,row in rows.items():
        if name == "E2" or (anchors is not None and name not in anchors):
            continue
        s = root
        for c in row:
            t = item["table"]["table"][s][str(c)]
            fixed[s,c] = t
            starts[c].add(s)
            ends[c].add(t)
            s = t
    with Solver(name="cadical195") as sat:
        for i in range(len(eye)+1):
            opts = [var(i,s) for s in range(6)]
            sat.add_clause(opts)
            for a,b in combinations(opts,2):
                sat.add_clause([-a,-b])
        sat.add_clause([var(0,root)])
        if domains_only:
            for state, row in enumerate(item["table"]["table"]):
                for c in row:
                    starts[int(c)].add(state)
            for i,c in enumerate(eye):
                for s in set(range(6))-starts[c]:
                    sat.add_clause([-var(i,s)])
                for s in starts[c]:
                    sat.add_clause([-var(i+1,s)])
            fixed.clear()
            ends.clear()
        for i,c in enumerate(eye):
            for s in range(6):
                if s in ends[c]:
                    sat.add_clause([-var(i,s)])
                if s in starts[c]:
                    sat.add_clause([-var(i+1,s)])
                if (s,c) in fixed:
                    sat.add_clause([-var(i,s),var(i+1,fixed[s,c])])
        for i,j in combinations(range(len(eye)),2):
            if eye[i] != eye[j]:
                continue
            for s in range(6):
                sat.add_clause([-var(i,s),-var(j+1,s)])
                sat.add_clause([-var(j,s),-var(i+1,s)])
                for t in range(6):
                    sat.add_clause([-var(i,s),-var(j,s),-var(i+1,t),var(j+1,t)])
        for i in range(len(eye)):
            for s in range(6):
                sat.add_clause([-var(i,s),-var(i+1,s)])
        if ties:
            # One different ciphertext pair forces distinct states; a common
            # permutation keeps them distinct all the way through the repeat.
            assert eye[39:71] != eye[74:106]
            for i in range(33):
                for s in range(6):
                    sat.add_clause([-var(39+i,s),-var(74+i,s)])
        for attempt in range(500):
            if not sat.solve():
                return dict(status="UNSAT", refinements=attempt)
            model = set(sat.get_model())
            path = [next(s for s in range(6) if var(i,s) in model) for i in range(len(eye)+1)]
            if not ties:
                return dict(status="SAT", path=path)
            edge = [(s,c,t) for s,c,t in zip(path,eye,path[1:])]
            graph = defaultdict(list)
            for i in range(32):
                a,b = edge[39+i],edge[74+i]
                graph[a].append((b,i))
                graph[b].append((a,i))
            clauses = set()
            for start in graph:
                todo = [(start,())]
                seen = {start}
                for node,route in todo:
                    if node!=start and (start[0]==node[0] or start[2]==node[2]):
                        idx = {base+j+h for j in route for base in (39,74) for h in (0,1)}
                        clauses.add(tuple(sorted(-var(j,path[j]) for j in idx)))
                        continue
                    for nxt,i in graph[node]:
                        if nxt not in seen:
                            seen.add(nxt)
                            todo.append((nxt,route+(i,)))
            if not clauses:
                return dict(status="SAT-partial",path=path,refinements=attempt)
            for clause in clauses:
                sat.add_clause(clause)
        return dict(status="UNKNOWN",refinements=500)

def main():
    results = []
    for item in json.loads(charts.read_bytes())["results"]:
        assert fit(item,False)["status"]=="SAT"
        result = fit(item,True)
        # Shrink an exact exclusion to a subset-minimal set of frozen paths.
        anchors = [name for name in rows if name != "E2"]
        if result["status"] == "UNSAT":
            for name in list(anchors):
                subset = [n for n in anchors if n != name]
                if fit(item,True,subset)["status"] == "UNSAT":
                    anchors = subset
        domain_relaxation = fit(item,True, domains_only=True)
        results.append(dict(index=item["index"], sufficient_frozen_panels=anchors,
                            domain_relaxation=domain_relaxation, **result))
    out = dict(coords="raw0 all nine whole panels; eight state paths frozen",results=results,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,charts,Path(__file__))})
    (here/"rare_state_e2_refit.json").write_text(json.dumps(out,indent=2))
    print([(r["index"],r["status"]) for r in results])

if __name__=="__main__":
    main()


