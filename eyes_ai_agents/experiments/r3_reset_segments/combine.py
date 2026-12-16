"""Combine pairwise segmentation and direct adjacent-repeat constraints."""

import hashlib
import json
from functools import cache
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"r3_shape_divergence/graph.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


@cache
def color(edges):
    graph = {i:set() for i in range(9)}
    for u,v in edges:
        graph[u].add(v)
        graph[v].add(u)
    order = sorted(graph,key=lambda c:(-len(graph[c]),c))

    def attempt(remaining,groups):
        if not remaining:
            return True
        u,*tail = remaining
        for bucket in groups:
            if not graph[u]&bucket:
                blank = not bucket
                bucket.add(u)
                if attempt(tail,groups):
                    return True
                bucket.remove(u)
                if blank:
                    break
        return False

    return next(k for k in range(1,10) if attempt(order,[set() for _ in range(k)]))


def changes(raw):
    return [[i+1,v] for i,v in enumerate(raw) if not i or raw[i-1] != v]


def main():
    direct = json.loads(PRIOR.read_bytes())
    path = HERE/"result.json"
    result = json.loads(path.read_bytes())["target"]
    observed = direct["edges"]
    pairs = list(combinations(range(9),2))
    names = direct["names"]
    raw = json.loads((ROOT/"data/corpus.json").read_bytes())["full"]
    combined = {}
    upper = 103
    base = [color(tuple(sorted((a,b) for a,b,t,*_ in observed if t <= at))) for at in range(1,upper+1)]
    for width,reports in result.items():
        times = {}
        for s in reports[f"{names[0]}-{names[1]}"]:
            usable = {}
            for i,j,t,*_ in observed:
                a,b = names[i],names[j]
                reset = reports[f"{a}-{b}"][s]["horizon"]
                limit = min(len(raw[a]),len(raw[b]))-1
                usable[i,j] = min(t,reset+1) if reset < limit else t
            times[s] = usable
        matrix = {s:[color(tuple(p for p in pairs if flags[p] <= at)) for at in range(1,upper+1)]
                  for s,flags in times.items()}
        minimum = [min(v[i] for v in matrix.values()) for i in range(upper)]
        combined[width] = dict(weakest=changes(minimum),by_stride={s:changes(r) for s,r in matrix.items()},
                               strict=sum(a>b for a,b in zip(minimum,base,strict=True)))
        print(width,combined[width]["weakest"],combined[width]["strict"],flush=True)
    print("base",changes(base),flush=True)
    report = dict(combined=combined,base=changes(base),
                  hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in
                          (PRIOR,path,Path(__file__),HERE/"GRAPH_PLAN.md",ROOT/"data/corpus.json")})
    (HERE/"combined.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
