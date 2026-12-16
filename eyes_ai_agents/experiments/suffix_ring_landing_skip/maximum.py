import hashlib
import json
import runpy
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
SOURCES = HERE/"sources.json"
elim = runpy.run_path(str(HERE.parent/"suffix_ring_deleted_cycles/run.py"))["Elimination"]


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def scan(rows,ring):
    graph = defaultdict(lambda:defaultdict(list))
    for p,row in rows.items():
        for t in range(3,len(row)):
            a,b,c = row[t-2:t+1]
            if a!=c:
                graph[a,c][b].append([p,t])
    forced, choices, impossible = [],[],[]
    equations = elim(83)
    for a,c in sorted(graph):
        if a>=c or (c,a) not in graph:
            continue
        forward,back = graph[a,c],graph[c,a]
        possible = sorted({next(iter(d)) for d in (forward,back) if len(d)==1})
        info = dict(endpoints=[a,c],forward=forward,reverse=back,midpoint_choices=possible)
        if not possible:
            impossible.append(info)
        elif len(possible)==1:
            forced.append(info)
            equations.impose({a:1,c:1,possible[0]:-2},0)
        else:
            choices.append(info)
        if ring:
            q = {x:i for i,x in enumerate(ring)}
            assert sum((q[a]+q[c]-2*q[b])%83==0 for b in possible)==1
    collisions = [[a,c] for a in range(83) for c in range(a+1,83)
                  if equations.fixed({a:1,c:-1})==0]
    if ring:
        assert not collisions and not impossible
    return dict(forced=forced,choices=choices,impossible=impossible,rank_collisions=collisions)


def main():
    src = read(SOURCES)
    rows = [p["rows"] for p in src]+[read(CORPUS)["full"]]
    keys = [p["ring"] for p in src]+[None]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    results = [scan(r,k) for r,k in zip(rows,keys,strict=True)]
    deps = [CORPUS,SOURCES,HERE/"MAXIMUM_PLAN.md",Path(__file__).resolve()]
    out = dict(cases=results,hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in deps},
               key_hashes=[sha(bytes(k)) for k in keys if k])
    target = HERE/"maximum.json"
    assert not target.exists()
    target.write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print([{name:len(items) for name,items in case.items()} for case in results])


if __name__=="__main__":
    main()
