import hashlib
import itertools
import json
import runpy
from collections import defaultdict, deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE/"run.py"))
graph, read = base["graph"], base["read"]


def audit_arcs():
    for size in range(3,10):
        for a,c in itertools.permutations(range(size),2):
            use = [b for b in range(size) if b!=a and b!=c]
            for b,d in itertools.product(use,repeat=2):
                first = [j for j in range(size) if j!=b]
                second = [j for j in range(size) if j!=d]
                forward = (first.index(c)-first.index(a))%(size-1)
                same = (second.index(c)-second.index(a))%(size-1)
                back = (second.index(a)-second.index(c))%(size-1)
                assert abs(forward-same)<=1
                assert abs(forward+back-(size-1)) <= (0 if b==d else 1)


def shortest(adj, start, end):
    distances = {start:0}
    queue = deque([(start,0)])
    while queue:
        node,d = queue.popleft()
        if distances[node]!=d:
            continue
        if node==end:
            return d
        for other,w in adj[node].items():
            new = d+w
            if new < distances.get(other,float("inf")):
                distances[other] = new
                if w:
                    queue.append((other,new))
                else:
                    queue.appendleft((other,new))
    return None


def scan(rows,ties,ring):
    words,labels,cycles,ineq,_ = graph(rows,ties)
    values = base["physical"](ring,words,labels,cycles,ineq) if ring else None
    segments = defaultdict(list)
    tied_ids = {labels[words[tuple(cell)]] for t in ties for cell in t["cells"]}
    zero = {labels[a,b,c] for a,b,c in labels if a==c}
    for (a,b,c),i in labels.items():
        if a!=c:
            assert i not in zero
            x,y = sorted((a,c))
            segments[x,y].append((b,1 if a==x else -1,i))
    adj = defaultdict(dict)
    comparisons = 0
    for arcs in segments.values():
        for (b,ds,i),(d,dt,j) in itertools.combinations(arcs,2):
            w = int(b!=d)
            comparisons += 1
            if values:
                assert abs(ds*(values[i]-41)-dt*(values[j]-41))<=w
            for s in (-1,1):
                x,y = (i,s*ds),(j,s*dt)
                adj[x][y] = min(w,adj[x].get(y,1))
                adj[y][x] = min(w,adj[y].get(x,1))
    bounds = {}
    for i in sorted({i for i,_ in adj}):
        d = shortest(adj,(i,1),(i,-1))
        if d is not None and d//2 < 40:
            bounds[i] = d//2
            if values:
                assert abs(values[i]-41)<=bounds[i]
    witnesses = []
    for i,bound in bounds.items():
        witnesses.append(dict(bound=bound,tied=i in tied_ids,
              cells=[list(cell) for cell,word in words.items() if labels[word]==i]))
    return dict(comparisons=comparisons,graph_classes=len({i for i,_ in adj}),
                bounded=witnesses, midpoint_locks=sum(b==0 for b in bounds.values()))


def main():
    audit_arcs()
    corpus,source,policy = [base[x] for x in ("CORPUS","SOURCE","POLICY")]
    src = read(source)
    rows = [p["rows"] for p in src]+[read(corpus)["full"]]
    keys = [p["ring"] for p in src]+[None]
    loc = read(policy)["retained"]
    result = []
    for r,k in zip(rows,keys,strict=True):
        assert sum(map(len,r.values()))==1036
        result.append([scan(r,ties,k) for ties in ([],loc)])
    deps = [corpus,source,policy,HERE/"run.py",HERE/"REVERSE_PLAN.md",Path(__file__).resolve()]
    record = dict(cases=result,key_hashes=[hashlib.sha256(bytes(k)).hexdigest() for k in keys if k],
        hashes={p.relative_to(base["ROOT"]).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in deps})
    (HERE/"reverse.json").write_text(json.dumps(record,indent=2)+"\n",encoding="ascii")
    print([[(p["comparisons"],p["graph_classes"],p["midpoint_locks"],len(p["bounded"])) for p in r] for r in result])
    print(result[2][1]["bounded"][:10])


if __name__=="__main__":
    main()
