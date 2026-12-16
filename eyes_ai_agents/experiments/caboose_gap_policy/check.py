from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
r = json.loads((here/"result.json").read_bytes())
s = json.loads((here/"reset.json").read_bytes())
for report in (r,s):
    for path,h in report["hashes"].items():
        assert hashlib.sha256((root/path).read_bytes()).hexdigest()==h
corpus = json.loads((root/"data/corpus.json").read_bytes())
rows = {n:corpus["full"][n] for n in corpus["names"]}
order = {n:i for i,n in enumerate(rows)}
for name,result in r["results"].items():
    for c in result["cases"]:
        diagonals = defaultdict(set)
        for group in c["groups"]:
            for (a,t),(b,u) in combinations(sorted(group,key=lambda x:(order[x[0]],x[1])),2):
                diagonals[a,b,u-t].add(t+1)
        bad = set()
        run_count = 0
        for (a,b,d),times in diagonals.items():
            for t in times:
                if t-1 in times:
                    continue
                hi = t+1
                while hi in times:
                    hi += 1
                run_count += 1
                x,y = rows[a][t:hi],rows[b][t+d:hi+d]
                if [x.index(v) for v in x]!=[y.index(v) for v in y]:
                    bad.add(((a,t,hi),(b,t+d,hi+d)))
        assert run_count==c["outcome"]["run_count"]
        assert bad=={(tuple(e["left"]),tuple(e["right"])) for e in c["outcome"]["conflicts"]}

prefix = json.loads((root/"experiments/toggle27_reset/result.json").read_bytes())["links"]
states = [(n,t) for n,row in rows.items() for t in range(len(row))]
node = {c:i*83 for i,c in enumerate(states)}
def read(c):
    n,t = c
    return node[n,t]+rows[n][t+1]
for name,branches in s["results"].items():
    for original,report in zip(r["results"][name]["cases"],branches,strict=True):
        assert (original["boundary"],original["tie"])==(report["boundary"],report["tie"])
        groups = original["groups"]
        labels = {tuple(c):i for i,g in enumerate(groups) for c in g}
        anchors = [(read(g[0]),read(c)) for g in groups for c in g[1:]]
        anchors += [(node[tuple(a)]+v,node[tuple(b)]+v) for a,b in prefix for v in range(83)]
        parent = list(range(83*len(states)+2))
        def find(x):
            while parent[x]!=x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for x,y,reason in report["result"]["trace"]:
            if reason[0]=="anchor":
                assert (x,y)==anchors[reason[1]]
            else:
                _,i,a,b = reason
                assert reason[0]=="transport" and find(a)==find(b)
                assert x-a==y-b and abs(x-a)==83
                assert labels[states[min(x,a)//83]]==labels[states[min(y,b)//83]]==i
            u,v = sorted((find(x),find(y)))
            parent[v] = u
        collision = report["result"].get("collision")
        if collision:
            a,b = collision
            assert a!=b and a//83==b//83 and find(a)==find(b)
        else:
            assert all(len({find(i+v) for v in range(83)})==83 for i in node.values())
print("PASS independent same-input runs and common-reset transport traces")
