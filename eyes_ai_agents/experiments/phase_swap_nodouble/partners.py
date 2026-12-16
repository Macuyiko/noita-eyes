from collections import defaultdict,deque
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/phase_swap_nodouble/result.json","experiments/phase_swap_nodouble/PARTNER_PLAN.md",
         "experiments/phase_swap_nodouble/partners.py"]
corpus,policy,prior = [json.loads((root/p).read_bytes()) for p in files[:3]]
rows = corpus["full"]
assert sum(map(len,rows.values()))==1036
groups = [[(n,t+1) for n,t in g] for g in next(p["groups"] for p in policy["policies"] if p["name"]=="full139")]
first = {(n,v):row.index(v,1) for n,row in rows.items() for v in set(row[1:])}
by_cell = {cell:i for i,g in enumerate(groups) for cell in g}

def after(gate,n,t):
    if gate=="clock":
        return t%2
    return rows[n][1:t+1].count(27)%2 if gate=="27" else int(n=="E4" and t>=33)

def certify(indices):
    adjacency = defaultdict(list)
    previous = {}
    for i in indices:
        g = groups[i]
        for n,t in g:
            cell = n,t
            before = previous.setdefault((n,rows[n][t]),cell)
            for other in (g[0],before):
                adjacency[other].append(cell)
                adjacency[cell].append(other)
    for i in indices:
        panels = defaultdict(list)
        for n,t in groups[i]:
            if first[n,rows[n][t]]==t:
                panels[n].append(t)
        for n,times in panels.items():
            if len(times)<2:
                continue
            s,u = sorted(times)[:2]
            start = n,s
            pending = deque([start])
            seen = {start:None}
            while pending:
                cell = pending.popleft()
                if cell[0]==n and cell[1]<s:
                    path = [cell]
                    while seen[path[-1]] is not None:
                        path.append(seen[path[-1]])
                    return dict(panel=n,first=[s,u],path=path[::-1])
                for other in adjacency[cell]:
                    if other not in seen:
                        seen[other] = cell
                        pending.append(other)
    return None

results = []
for case in prior["results"]:
    if len(set(case["partition"]))!=1:
        continue
    excluded = {by_cell["E4",t] for t in case["cover"]}
    for gate in ("27","mixed","clock"):
        if gate=="clock":
            assert [0,0] in case["cases"][gate]["0"]["possible"]
        else:
            assert case["cases"][gate]["0"]["possible"]==[[0,1]]
        indices = [i for i,g in enumerate(groups) if i not in excluded and
                   {after(gate,n,t) for n,t in g if t+1<len(rows[n])}=={0,1}]
        cert = certify(indices)
        print(gate,case["cover"],len(indices),cert)
        results.append(dict(gate=gate,cover=case["cover"],protected=indices,certificate=cert))
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"partners.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")
