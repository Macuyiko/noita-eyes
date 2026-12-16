from functools import cache
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/caboose_origin_certificate/result.json","experiments/unseen_swap_bound/result.json",
         "experiments/unseen_origin_pool/PLAN.md","experiments/unseen_origin_pool/run.py"]


def minimum_cover(demands):
    edges = frozenset(pair for g in demands if len(g)>=3 for pair in combinations(sorted(g),2))

    @cache
    def solve(edges):
        if not edges:
            return ()
        adj = {}
        for a,b in edges:
            adj.setdefault(a,set()).add(b)
            adj.setdefault(b,set()).add(a)
        a = max(adj,key=lambda v:(len(adj[v]),-v))
        neighbors = adj[a]
        choose = (a,)+solve(frozenset(e for e in edges if a not in e))
        block = neighbors|{a}
        reject = tuple(sorted(neighbors))+solve(frozenset(e for e in edges if not block.intersection(e)))
        return min((choose,reject),key=lambda x:(len(x),sorted(x)))

    answer = sorted(solve(edges))
    assert all(a in answer or b in answer for a,b in edges)
    return answer,solve.cache_info().currsize,len(edges)


def main():
    assert minimum_cover([{1,2,3},{3,4,5}])[0] in ([1,3,4],[1,3,5],[2,3,4],[2,3,5])
    corpus,policy,caboose,prior = [json.loads((ROOT/p).read_bytes()) for p in FILES[:4]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    first = {(n,v):row.index(v,1) for n,row in rows.items() for v in set(row[1:])}
    def labels(cells):
        return {rows[n][t] for n,t in cells if first[n,rows[n][t]]==t}
    anchors = [x["cell"] for x in caboose["anchors"]]
    columns = [labels((n,t+k) for n,t in anchors) for k in range(9)]
    covers = prior["results"]["full139"][0]["fixed_covers"]
    result = {}
    for p in policy["policies"]:
        name = p["name"]
        if name not in ("full139","P4","P4_data"):
            continue
        groups = [{(n,t+1) for n,t in g} for g in p["groups"]]
        counts = []
        for cover in covers:
            selected = {("E4",t) for t in cover}
            demands = [labels(g) for g in groups if not selected.intersection(g)]
            chosen,nodes,edges = minimum_cover(demands)
            counts.append(dict(cover=cover,pool=chosen,nodes=nodes,edges=edges,
                               demands=[sorted(g) for g in demands if len(g)>=3]))
        result[name] = counts
        print(name,[(len(x["pool"]),x["edges"]) for x in counts])
    chosen,nodes,edges = minimum_cover(columns)
    print("Caboose",list(map(sorted,columns)),len(chosen),edges)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,caboose=list(map(sorted,columns)),
                                                   pool=chosen,policies=result),indent=2)+"\n")


if __name__=="__main__":
    main()
