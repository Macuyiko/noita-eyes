from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.switched_reads.run import analyze

FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/marker_policy_dependence/result.json","experiments/caboose_flanks/continuation.json",
         "experiments/switched_reads/run.py","experiments/caboose_gap_policy/PLAN.md",
         "experiments/caboose_gap_policy/run.py"]


def close(groups):
    parent = {}
    def find(x):
        while parent.setdefault(x,x)!=x:
            x = parent[x]
        return x
    for g in groups:
        for cell in g:
            parent[find(tuple(cell))] = find(tuple(g[0]))
    output = defaultdict(list)
    for c in sorted(parent):
        output[find(c)].append(c)
    return list(output.values())


def main():
    corpus,policies,prior,gaps = [json.loads((ROOT/p).read_bytes()) for p in FILES[:4]]
    rows = {n:corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1036
    bases = {p["name"]:p["groups"] for p in policies["policies"] if p["name"] in ("P4","P4_data","full139")}
    bases["windows"] = [[(a,s+i-1),(b,t+i-1)] for a,s,b,t,L in prior["maximal"] for i in range(L)]
    bases["none"] = []
    locations = [("E2",45),("E2",80),("W1",40),("W1",70)]
    result = {}
    for name,base in bases.items():
        original = close(base)
        labels = {cell:i for i,g in enumerate(original) for cell in g}
        control = analyze(rows,original)
        if name in ("P4","P4_data"):
            assert not control["conflicts"]
        if name=="full139":
            assert len(control["conflicts"])==1
        cases = []
        for g in gaps["cases"]:
            boundary = g["boundary"]
            additions = [[(n,t+k-1+2*(n=="W1" and k>=boundary)) for n,t in locations] for k in range(24)]
            skipped = [[(n,t+boundary+k-1) for n,t in locations if n=="W1"] for k in range(2)]
            existing = [sum(a in labels and labels[a]==labels.get(b) for a,b in combinations(c,2)) for c in additions]
            for tie in (False,True):
                combined = close(base+additions+(skipped if tie else []))
                checked = analyze(rows,combined)
                cases.append(dict(boundary=boundary,tie=tie,existing=existing,groups=combined,outcome=checked))
                print(name,boundary,tie,len(combined),sum(existing),
                      [(x["left"],x["right"],x["minimum"]) for x in checked["conflicts"]],flush=True)
        result[name] = dict(control=control,cases=cases)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=result))+"\n")


if __name__=="__main__":
    main()
