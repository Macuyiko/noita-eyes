from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/marker_policy_dependence/result.json",
         "experiments/toggle_digit_projection/PLAN.md","experiments/toggle_digit_projection/run.py"]


def digits(v):
    return v//25,v//5%5,v%5


def odd_components(keys,groups,prefix):
    parent = {v:v for v in keys.values()}
    def find(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for g in groups:
        anchor = keys[tuple(g[0])]
        for cell in g[1:]:
            parent[find(keys[tuple(cell)])] = find(anchor)
    counts = Counter(find(keys[c]) for c in prefix)
    odd = defaultdict(list)
    for k in parent:
        r = find(k)
        if counts[r]%2:
            odd[r].append(k)
    return sorted(sorted(g) for g in odd.values())


def main():
    assert odd_components({"a":(0,),"b":(1,)},[],["a"])==[[(0,)]]
    assert odd_components({"a":(0,),"b":(0,)},[],["a","b"])==[]
    corpus,policy,windows = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    contexts = {(n,t): ((-1,-1,-1) if t==1 else digits(row[t-1]))+digits(v)
                for n,row in rows.items() for t,v in enumerate(row[1:],1)}
    groups = {p["name"]:[[(n,t+1) for n,t in g] for g in p["groups"]]
              for p in policy["policies"] if p["name"] in ("full139","P4","P4_data")}
    groups["windows"] = [[(a,s+k),(b,t+k)] for a,s,b,t,length in windows["maximal"]
                         for k in range(length)]
    seam = [[("E4",t),("E5",t+1)] for t in range(51,98)]
    prefix = [("E4",t) for t in range(1,51)]+[("E5",t) for t in range(1,52)]
    results = []
    for mask in range(64):
        keys = {c:tuple(v for i,v in enumerate(s) if mask>>i&1) for c,s in contexts.items()}
        frequency = Counter(keys.values())
        results.append(dict(mask=mask,policies={p:[
            dict(keys=comp, count=sum(frequency[k] for k in comp))
            for comp in odd_components(keys,g+seam,prefix)] for p,g in groups.items()}))
    for p in groups:
        survivors = [r for r in results if r["policies"][p]]
        best = min(r["mask"].bit_count() for r in survivors)
        print(p,len(survivors),best,[(r["mask"],[(len(c["keys"]),c["count"]) for c in r["policies"][p]])
                                    for r in survivors if r["mask"].bit_count()==best])
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
