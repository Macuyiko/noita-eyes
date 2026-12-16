from collections import Counter,defaultdict
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","data/relations.json","experiments/xgak_policy_closure/result.json",
         "experiments/marker_policy_dependence/PLAN.md","experiments/marker_policy_dependence/run.py"]


def odd_components(rows,groups):
    parent = list(range(83))
    def find(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for group in groups:
        n,t = group[0]
        a = rows[n][t]
        for m,u in group[1:]:
            parent[find(rows[m][u])] = find(a)
    counts = Counter(find(v) for v in rows["E4"][1:51]+rows["E5"][1:52])
    output = defaultdict(list)
    for v in range(83):
        root = find(v)
        if counts[root]%2:
            output[root].append(v)
    return sorted(output.values())


def main():
    corpus,relations,policy = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = {n:corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1036
    windows = relations["windows"]
    def contained(w,s):
        a,i,b,j,l = w
        c,k,d,h,m = s
        return (a,b,j-i)==(c,d,h-k) and k<=i and i+l<=k+m
    maximal = [w for w in windows if not any(w!=s and contained(w,s) for s in windows)]
    assert len(maximal)==4
    primary = []
    for mask in range(16):
        groups = [[(a,i+t),(b,j+t)] for k,(a,i,b,j,l) in enumerate(maximal)
                  if mask>>k&1 for t in range(l)]
        odd = odd_components(rows,groups)
        primary.append(dict(mask=mask,odd=odd))
    cases = {}
    for p in policy["policies"]:
        if p["name"] not in ("full139","P4","P4_data"):
            continue
        groups = [[(n,t+1) for n,t in g] for g in p["groups"]]
        assert odd_components(rows,groups)==[[27]]
        drops = []
        for i,g in enumerate(groups):
            odd = odd_components(rows,groups[:i]+groups[i+1:])
            drops.append(dict(group=i,raw=g,odd=odd))
        cases[p["name"]] = drops
        print(p["name"],sum(x["odd"]!=[[27]] for x in drops))
    print("four windows",len(primary[-1]["odd"]),primary[-1]["odd"])
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,maximal=maximal,primary=primary,cases=cases))+"\n")


if __name__=="__main__":
    main()
