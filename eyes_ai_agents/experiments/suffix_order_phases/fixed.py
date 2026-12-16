from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root / "data/corpus.json"
relations = root / "experiments/marker_policy_dependence/result.json"
rows = json.loads(source.read_bytes())["full"]
windows = json.loads(relations.read_bytes())["maximal"]


def conflict(edges):
    graph = defaultdict(list)
    for b, e, d, witness in edges:
        graph[b].append((e, d, witness))
        graph[e].append((b, -d, witness[::-1]))
    offset, trace = {}, {}
    for seed in graph:
        if seed in offset:
            continue
        offset[seed], trace[seed] = 0, []
        todo = [seed]
        for b in todo:
            for e, d, witness in graph[b]:
                candidate = (offset[b] + d) % 82
                if e not in offset:
                    offset[e] = candidate
                    trace[e] = trace[b] + [witness]
                    todo.append(e)
                elif candidate != offset[e]:
                    return trace[b] + [witness] + [w[::-1] for w in reversed(trace[e])]


assert conflict([(0,1,5,[0,1]),(1,2,3,[1,2]),(0,2,8,[0,2])]) is None
assert conflict([(0,1,5,[0,1]),(1,2,3,[1,2]),(0,2,9,[0,2])])
results = {}
for gap, trim, ring, descending in product((11,12), (0,1), (0,1), (0,1)):
    ties = [((a,p+d),(b,q+d)) for i,(a,p,b,q,n) in enumerate(windows)
            if not trim or i not in (1,2) for d in range(trim,n)]
    for d in range(trim,24):
        w = d + 2 * (d >= gap)
        ties.extend([(("E2",45+d), cell) for cell in
                     (("E2",80+d),("W1",40+w),("W1",70+w))])

    def static(cell):
        name, t = cell
        a,b,c = rows[name][t-2:t+1]
        r = (a-b-1)%83 if ring else a-(a>b)
        s = c-(c>b)
        return b, (81-s if descending else s)-r

    edges = []
    for left,right in ties:
        b, u = static(left)
        e, v = static(right)
        edges.append((b,e,u-v,[left,right]))
    cycle = conflict(edges)
    if cycle:
        assert all((tuple(a),tuple(b)) in ties or (tuple(b),tuple(a)) in ties for a,b in cycle)
        directed = [(static(a),static(b)) for a,b in cycle]
        assert all(y[0] == directed[(i+1)%len(cycle)][0][0] for i,(_,y) in enumerate(directed))
        residue = sum(x[1]-y[1] for x,y in directed)%82
        assert residue
        result = dict(cycle=cycle,residue=residue)
    else:
        result = None
    results[f"{gap}_{trim}_{ring}_{descending}"] = result
    print(gap,trim,ring,descending,None if not result else (len(cycle),residue))
inputs = [source,relations,here/"REDUCTION_PLAN.md",Path(__file__)]
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in inputs}
(here/"fixed.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
