import itertools
import json
import runpy
from collections import Counter, defaultdict, deque
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
PREV = HERE.parent/"landing_skip_hidden_modes"
audit = runpy.run_path(str(PREV/"check.py"))
read,sha = audit["read"],audit["sha"]


def basis(rows):
    vectors = {}

    def reduce(value):
        row = list(value)
        for i,old in vectors.items():
            if row[i]:
                row = [(x-row[i]*y)%83 for x,y in zip(row,old,strict=True)]
        return row

    for row in rows:
        v = reduce(row)
        pivot = next((i for i,x in enumerate(v) if x),None)
        if pivot is not None:
            inverse = pow(v[pivot],-1,83)
            vectors[pivot] = [x*inverse%83 for x in v]
    return reduce


def chain(adj,start,end):
    nodes = deque([start])
    prev = {start:None}
    while nodes and end not in prev:
        x = nodes.popleft()
        for y in sorted(adj[x]):
            if y not in prev:
                prev[y] = x
                nodes.append(y)
    if end not in prev:
        return []
    result = []
    while end is not None:
        result.append(end)
        end = prev[end]
    return result[::-1]


def check(rows,windows,scope):
    def form(*terms):
        value = [0]*83
        for x,coef in terms:
            value[x] = (value[x]+coef)%83
        return value
    ranks = []
    which = scope["which"]
    if which>=0:
        (p,a,b),(q,c,d) = windows[which]["cells"]
        for x,y in zip(rows[p][a:b],rows[q][c:d],strict=True):
            ranks.append(form((x,-1),(y,1),(rows[p][a],1),(rows[q][c],-1)))
    push = basis(ranks)
    projected = [push(form((a,-1),(b,1))) for a,b in scope["chords"]]
    endings = defaultdict(set)
    for row in rows.values():
        for a,b,c in zip(row[1:],row[2:],row[3:]):
            if a!=c:
                endings[a,c].add(b)
    assert [tuple(x) for x in scope["chords"]]==sorted(endings)
    forced_codes = {}
    for raw in scope["clauses"]:
        if len(raw)==1:
            (v,) = raw
            assert v<0
            a,c = scope["chords"][-v-1]
            reason = scope["forced"][str(-v)]
            if reason=="different_middle":
                assert len(endings[a,c])>1
            else:
                assert reason=="midpoint_collision" and len(endings[a,c])==1
                b = next(iter(endings[a,c]))
                q = basis(ranks+[form((a,1),(b,-2),(c,1))])
                clash = next((x,y) for x,y in itertools.combinations(range(83),2)
                             if not any(q(form((x,1),(y,-1)))))
                forced_codes[-v] = clash
            continue
        x,y = raw
        assert abs(x)!=abs(y)
        first = [v*(42 if x<0 else 1)%83 for v in projected[abs(x)-1]]
        second = [v*(42 if y<0 else 1)%83 for v in projected[abs(y)-1]]
        assert any(first) and any(second)
        assert first==[v*2%83 for v in second] or second==[v*2%83 for v in first]
    adj = defaultdict(set)
    for row in scope["clauses"]:
        a,b = (row*2) if len(row)==1 else row
        adj[-a].add(b)
        adj[-b].add(a)
    projection = scope["projected"]
    if projection is None:
        wit = None
        for v in sorted(adj):
            if v<0:
                continue
            left,right = chain(adj,v,-v),chain(adj,-v,v)
            if left and right and (wit is None or len(left)+len(right)<len(wit[0])+len(wit[1])):
                wit = [left,right]
        assert wit is not None
        return dict(projected=None,contradiction=wit,midpoint_collision=forced_codes)
    for cl in projection:
        original = [scope["tied"][abs(v)-1]*(1 if v>0 else -1) for v in cl]
        a,b = original*2 if len(original)==1 else original
        assert chain(adj,-a,b) or chain(adj,-a,a) or chain(adj,-b,b)
    return dict(projected=len(projection),midpoint_collision=forced_codes)


def main():
    path = HERE/"chords.json"
    res = read(path)
    for rel,digest in res["hashes"].items():
        assert sha(ROOT/rel)==digest
    data = [s["rows"] for s in read(HERE.parent/"suffix_ring_landing_skip/sources.json")]
    data.append(read(ROOT/"data/corpus.json")["full"])
    window = [r["windows"] for r in read(HERE.parent/"landing_skip_translation_states/result.json")["cases"]]
    checks = [[check(rows,w,r) for r in c] for rows,w,c in zip(data,window,res["cases"],strict=True)]
    old = read(PREV/"result.json")
    this = read(HERE/"result.json")
    case = next(r for r in this["target"][0] if r["which"]==0)
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    *_,base,bank,_ = audit["context"](data[-1],ties,2)
    bank.update(tuple(r["clause"]) for group in old["target"] for x in group for r in x["fresh"])
    bank.update(tuple(r["clause"]) for r in case["new"])
    expanded = []
    with Solver(name="g4",bootstrap_with=[*base,*case["extra"],*sorted(bank)]) as solver:
        assert solver.solve()
        for clause in res["cases"][-1][0]["projected"]:
            if solver.solve(assumptions=[-v for v in clause]):
                expanded.append(clause)
    out = dict(status="PASS",cases=checks,H1_new=expanded,result_sha256=sha(path),
               checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"chords_audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print([(r["projected"],r.get("contradiction")) for r in checks[-1]],"H1 new",len(expanded))


if __name__=="__main__":
    main()
