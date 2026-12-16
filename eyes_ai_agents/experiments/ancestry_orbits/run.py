from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/ancestry_orbits/PLAN.md","experiments/ancestry_orbits/run.py"]


def traces(rows,lag):
    result = {}
    for n,row in rows.items():
        ancestry = list(range(83))
        phase = 0
        for t,v in enumerate(row[1:],1):
            result[n,t] = (phase,ancestry[v])
            if lag and t>lag:
                u = row[t-lag]
                ancestry[v],ancestry[u] = ancestry[u],ancestry[v]
            phase ^= v==27
    return result


def components(labels,groups):
    parent = list(range(83))
    def root(v):
        while parent[v]!=v:
            v = parent[v]
        return v
    for group in groups:
        anchor = {}
        for n,t in group:
            phase,v = labels[n,t+1]
            parent[root(v)] = root(anchor.setdefault(phase,v))
    parts = defaultdict(list)
    for v in range(83):
        parts[root(v)].append(v)
    return sorted(parts.values(),key=lambda g:(-len(g),g))


def collision(rows,labels,group_of):
    for a,b in combinations(rows,2):
        left = {}
        right = {}
        for t in range(1,min(len(rows[a]),len(rows[b]))):
            p,x = labels[a,t]
            q,y = labels[b,t]
            if p==q and (a,t) in group_of and group_of[a,t]==group_of.get((b,t)):
                if x in left and left[x][0]!=y:
                    return [a,b,left[x][1],t]
                if y in right and right[y][0]!=x:
                    return [a,b,right[y][1],t]
                left[x] = (y,t)
                right[y] = (x,t)
            if p!=q or rows[a][t]!=rows[b][t]:
                left.clear()
                right.clear()
    return None


def main():
    toy = {"a":[0,5,1,5]}
    assert traces(toy,1)["a",3]==(0,1)
    assert components({("a",1):(0,3),("b",1):(0,4)},[[("a",0),("b",0)]])[0]==[3,4]
    corpus,policies = [json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows = {n:corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1036
    policies = {p["name"]:p["groups"] for p in policies["policies"]
                if p["name"] in ("full139","P4","P4_data")}
    group_of = {p:{(n,t+1):i for i,g in enumerate(groups) for n,t in g}
                for p,groups in policies.items()}
    results = []
    for lag in range(max(map(len,rows.values()))-2):
        labels = traces(rows,lag)
        cases = {p:dict(piles=components(labels,g),collision=collision(rows,labels,group_of[p]))
                 for p,g in policies.items()}
        results.append(dict(lag=lag,cases=cases))
    for p in policies:
        print(p,min(len(r["cases"][p]["piles"][0]) for r in results),
              sum(r["cases"][p]["collision"] is not None for r in results))
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
