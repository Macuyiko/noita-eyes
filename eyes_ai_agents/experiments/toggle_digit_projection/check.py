import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
r = json.loads((here/"result.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
p = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]
g = {s["name"]:[[(n,t+1) for n,t in group] for group in s["groups"]] for s in p}
w = json.loads((root/"experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
g["windows"] = [[(n,t+i),(m,u+i)] for n,t,m,u,L in w for i in range(L)]
cells = {(n,t):tuple(int(x) for v in row[t-1:t+1] for x in
                     str(v//25)+str(v//5%5)+str(v%5))
         for n,row in rows.items() for t in range(1,len(row))}
cells = {c:(-1,-1,-1)+s[3:] if c[1]==1 else s for c,s in cells.items()}
seam = [[("E4",t),("E5",t+1)] for t in range(51,98)]
for row in r["results"]:
    key = {c:tuple(x for i,x in enumerate(d) if row["mask"]&(1<<i)) for c,d in cells.items()}
    for name,odd in row["policies"].items():
        graph = {v:set() for v in key.values()}
        for group in g[name]+seam:
            vals = {key[c] for c in group}
            for v in vals:
                graph[v].update(vals)
        unseen = set(graph)
        expected = []
        while unseen:
            start = min(unseen)
            visited = {start}
            pending = [start]
            while pending:
                extra = graph[pending.pop()]-visited
                visited.update(extra)
                pending.extend(extra)
            unseen -= visited
            hits = [c for c,v in key.items() if v in visited]
            if sum((n=="E4" and t<51) or (n=="E5" and t<52) for n,t in hits)%2:
                expected.append(dict(keys=[list(v) for v in sorted(visited)],count=len(hits)))
        assert sorted(expected,key=lambda c:c["keys"])==odd
        if row["mask"] in (0,14,56):
            for component in odd:
                active = set(map(tuple,component["keys"]))
                for t in range(51,99):
                    a = sum(key["E4",i] in active for i in range(1,t))%2
                    b = sum(key["E5",i] in active for i in range(1,t+1))%2
                    assert a!=b
                if row["mask"]==14 and component["keys"]==[[1,3,3]]:
                    assert [c for c,v in key.items() if v in active]==[("E4",33)]
print("PASS 256 independent component calculations and seam phase replay")
