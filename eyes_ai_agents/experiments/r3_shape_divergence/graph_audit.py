"""Check all adjacent-equality witnesses and exact graph coloring bounds."""

import hashlib
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(rows,edges,start):
    names = list(rows)
    raw = {(r[0],r[1]):r for r in edges}
    for i,j in combinations(range(len(names)),2):
        a,b = names[i],names[j]
        first = None
        for t,(x,y) in enumerate(zip(rows[a][start:],rows[b][start:]),start):
            if t+1 >= min(len(rows[a]),len(rows[b])):
                break
            if x == rows[b][t+1] or y == rows[a][t+1]:
                first = t
                break
        if first is None:
            assert (i,j) not in raw
        else:
            x,y,t,u,v,c = raw[(i,j)]
            assert t == first and {u,v} == {a,b} and rows[u][t] == rows[v][t+1] == c


def verify_coloring(timeline,edges,names):
    profile = []
    adjacency = {i:set() for i in range(len(names))}
    witnesses = []
    for t in sorted({e[2] for e in edges}):
        for a,b,s,*_ in edges:
            if s == t:
                adjacency[a].add(b)
                adjacency[b].add(a)
        # Use coloring by decreasing degree and exact low-color failure,
        # separate from the producer's up-front restricted growth strings.
        order = sorted(adjacency,key=lambda i:(-len(adjacency[i]),i))

        def accepts(bound):
            parts = [set() for _ in range(bound)]

            def search(i):
                if i == len(order):
                    return True
                x = order[i]
                for bucket in parts:
                    if not adjacency[x]&bucket:
                        empty = not bucket
                        bucket.add(x)
                        if search(i+1):
                            return True
                        bucket.remove(x)
                        if empty:
                            break
                return False
            return search(0)

        limit = next(k for k in range(1,len(names)+1) if accepts(k))
        if not profile or profile[-1][1] != limit:
            profile.append((t,limit))
            clique = next((p for p in combinations(range(len(names)),limit)
                           if all(y in adjacency[x] for x,y in combinations(p,2))),None)
            if clique:
                witnesses.append((t,[names[x] for x in clique]))
    assert profile == [(r["raw"],r["histories"]) for r in timeline]
    for item in timeline:
        given = item["color"]
        assert len(set(given)) == item["histories"]
        assert all(given[a] != given[b] for a,b,t,*_ in edges if t <= item["raw"])
    return witnesses


def main():
    raw = (HERE/"graph.json").read_bytes()
    graph = json.loads(raw)
    for path,h in graph["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == h
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    assert corpus["names"] == graph["names"]
    rows = {p:corpus["full"][p] for p in corpus["names"]}
    check(rows,graph["edges"],1)
    witnesses = verify_coloring(graph["timeline"],graph["edges"],graph["names"])
    out = dict(status="PASS",graph_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
               checked_edges=len(graph["edges"]),timeline=graph["timeline"],cliques=witnesses)
    (HERE/"graph_audit.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    print("verified",len(graph["edges"]),"cliques",witnesses)


if __name__ == "__main__":
    main()
