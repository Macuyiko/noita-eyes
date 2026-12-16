"""Derive trigger-history separation from cross-panel adjacent repeats."""

import hashlib
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
PRIOR = HERE.parent/"r3_shape_recovery"


def partitions(n):
    def extend(prefix,k):
        if len(prefix) == n:
            yield k,tuple(prefix)
        else:
            for c in range(k+1):
                yield from extend(prefix+[c],max(k,c+1))
    return sorted(extend([],0))


def arcs(rows,start):
    names = list(rows)
    found = []
    for i,j in combinations(range(len(names)),2):
        a,b = names[i],names[j]
        first = None
        for t in range(start,min(len(rows[a]),len(rows[b]))-1):
            if rows[a][t] == rows[b][t+1]:
                first = (t,a,b,rows[a][t])
            elif rows[b][t] == rows[a][t+1]:
                first = (t,b,a,rows[b][t])
            if first is not None:
                found.append((i,j,*first))
                break
    return found


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    raw = json.loads(CORPUS.read_bytes())
    rows = {p:raw["full"][p] for p in raw["names"]}
    assert sum(map(len,rows.values())) == 1036
    found = arcs(rows,1)
    allowed = partitions(9)
    timeline = []
    for t in sorted({edge[2] for edge in found}):
        used = [(i,j) for i,j,s,*_ in found if s <= t]
        count,color = next((k,p) for k,p in allowed if all(p[i] != p[j] for i,j in used))
        if not timeline or timeline[-1]["histories"] != count:
            timeline.append(dict(raw=t,histories=count,color=color,edges=len(used)))
    fits = []
    sources = [PRIOR/f"{i}.json" for i in range(2)]
    for p in sources:
        plant = json.loads(p.read_bytes())
        pair = arcs(plant["ciphertext"],0)
        for i,j,t,a,b,c in pair:
            assert any((x == 0) != (y == 0) for x,y in
                       zip(plant["tapes"][a][:t+1],plant["tapes"][b][:t+1],strict=True))
        fits.append(len(pair))
    output = dict(names=raw["names"],edges=found,timeline=timeline,controls=fits,num_partitions=len(allowed),
                  hashes={str(p.relative_to(ROOT)):digest(p) for p in
                          (CORPUS,*sources,HERE/"GRAPH_PLAN.md",Path(__file__))})
    (HERE/"graph.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print("edges",len(found),"early",sorted(found,key=lambda x:x[2])[:5],"timeline",timeline,"controls",fits,flush=True)


if __name__ == "__main__":
    main()
