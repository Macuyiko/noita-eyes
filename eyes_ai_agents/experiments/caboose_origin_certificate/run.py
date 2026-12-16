from collections import defaultdict
from itertools import combinations
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/marker_policy_dependence/result.json",
         "experiments/caboose_coordinates/result.json",
         "experiments/caboose_origin_certificate/PLAN.md","experiments/caboose_origin_certificate/run.py"]


def main():
    corpus,prior,caboose = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036

    def first_labels(cells):
        return sorted({rows[n][t] for n,t in cells if rows[n][t] not in rows[n][1:t]})

    anchors = sorted((m["panel"],m["start"]) for o in caboose["occurrences"] for m in o["matches"])
    assert len(anchors)==6
    runs = {c:rows[c[0]][c[1]:c[1]+9] for c in anchors}
    pairs = []
    for a,b in combinations(anchors,2):
        x,y = runs[a],runs[b]
        pairs.append(dict(left=a,right=b,implied_at=[k for k in range(1,9) if x[k]==x[0] and y[k]==y[0]]))
    parent = {}
    def find(c):
        while parent.setdefault(c,c)!=c:
            c = parent[c]
        return c
    for a,s,b,t,L in prior["maximal"]:
        for i in range(L):
            parent[find((a,s+i))] = find((b,t+i))
    groups = defaultdict(list)
    for c in parent:
        groups[find(c)].append(c)
    peak = max(len(first_labels(g)) for g in groups.values())
    result = dict(registered_max=peak,
                  anchors=[dict(cell=c,eye=runs[c][0],first=first_labels([c])!=[],
                                after_drop=len(first_labels([a for a in anchors if a!=c])))
                           for c in anchors],
                  distinct=first_labels(anchors),pairs=pairs)
    print(peak,result["distinct"],result["anchors"])
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,**result),indent=2)+"\n")


if __name__=="__main__":
    main()
