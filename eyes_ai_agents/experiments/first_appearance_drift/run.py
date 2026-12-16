from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
         "experiments/first_appearance_drift/PLAN.md", "experiments/first_appearance_drift/run.py"]
MOD = 83


def first_reads(rows):
    reads = {}
    for n,row in rows.items():
        seen = set()
        count = [0,0]
        phase = 0
        for t,v in enumerate(row[1:],1):
            if v not in seen:
                reads[n,t] = (v,phase,tuple(count))
                seen.add(v)
            count[phase] += 1
            phase ^= v == 27
    return reads


def links(reads, groups, shared):
    edges = []
    for group in groups:
        bins = defaultdict(list)
        for n,b in group:
            if (n,b+1) in reads:
                v,p,c = reads[n,b+1]
                bins[(None if shared else n,p)].append(((n,b+1),v if shared else (n,v),c))
        for items in bins.values():
            edges.extend((items[0], item) for item in items[1:])
    return edges


def check(edges, stride):
    adjacency = defaultdict(list)
    for i, ((_,x,a),(_,y,b)) in enumerate(edges):
        d = sum((u-v)*s for u,v,s in zip(a,b,stride,strict=True)) % MOD
        adjacency[x].append((y,d,i))
        adjacency[y].append((x,-d,i))
    relative = {}
    for start in adjacency:
        if start in relative:
            continue
        relative[start] = 0
        stack = [start]
        owners = {}
        while stack:
            x = stack.pop()
            value = relative[x]
            if value in owners:
                return ["COLLISION", start, x, owners[value], value]
            owners[value] = x
            for y,d,i in adjacency[x]:
                predicted = (value+d)%MOD
                if y in relative:
                    if relative[y]!=predicted:
                        return ["CYCLE", start, x, y, i, predicted, relative[y]]
                else:
                    relative[y] = predicted
                    stack.append(y)
    return ["OPEN"]


def main():
    assert first_reads({"n":[27,4,27,6,4]}) == {
        ("n",1):(4,0,(0,0)),("n",2):(27,0,(1,0)),("n",3):(6,1,(2,0))}
    edges = [(("a",3,(0,0)),("b",4,(1,0)))]
    assert check(edges,(1,0)) == ["OPEN"]
    assert check(edges,(0,1))[0] == "COLLISION"
    assert check(edges+[(("c",4,(0,0)),("d",3,(1,0)))],(1,0))[0] == "CYCLE"
    corpus, policy = [json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    reads = first_reads(rows)
    representatives = [(0,0),(0,1),*((1,s) for s in range(MOD))]
    assert len({(a*k%MOD,b*k%MOD) for a,b in representatives for k in range(1,MOD)})==MOD**2
    cases = {}
    for p in policy["policies"]:
        if p["name"] not in ("full139","P4","P4_data"):
            continue
        for shared in (False, True):
            edges = links(reads,p["groups"],shared)
            checks = [check(edges,s) for s in representatives]
            cases[f"{p['name']}_{shared}"] = dict(edges=edges, checks=checks)
            print(p["name"], shared, len(edges), {k: sum(c[0]==k for c in checks)
                                                   for k in ("OPEN","COLLISION","CYCLE")})
    hashes = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes, representatives=representatives,
                                                   cases=cases))+"\n")


if __name__ == "__main__":
    main()
