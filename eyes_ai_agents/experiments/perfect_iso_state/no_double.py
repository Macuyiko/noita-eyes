import itertools
import json
from collections import defaultdict, deque
from pathlib import Path

from state_loops import build, close, identities, runs, start_ties, state_graph
from word_closure import HERE, REPEATS, SOURCE, digest, graph

CAP = 20000


def screen(rows,tied,shared):
    rr = runs(rows,tied)
    edges, maps = state_graph(rows,rr,shared)
    eq = identities(edges)
    expanded = close(maps,eq,range(83))
    assert not expanded["failure"]
    op = {g:dict(m) for g,m in maps.items()}
    op.update({-g:{y:x for x,y in m.items()} for g,m in maps.items()})
    for _,_,g,x,y in expanded["derived"]:
        op[g][x] = y
        op[-g][y] = x
    op[0] = {x:x for x in range(83)}
    adj = defaultdict(list)
    for a,b,g in edges:
        adj[a].append((b,g))
        adj[b].append((a,-g))
    gathered = defaultdict(lambda:[{},{}])
    tags, _ = graph(rows, tied)
    reverse = {"matches": {}, "mismatches": {}}
    capped = expanded["capped"]

    def trace(key, target, prev):
        path = []
        z = target
        while prev[z] is not None:
            p,g = prev[z]
            assert (z[0],g) in adj[p[0]] and op[g][p[1]] == z[1]
            path.append((p,z,g))
            z = p
        assert z == key
        return path[::-1]

    for origin in sorted(adj):
        p,i = origin
        for role,j in enumerate((i,i+1)):
            if not 2 <= j < len(rows[p]):
                continue
            key = origin,rows[p][j]
            prev = {key:None}
            todo = deque([key])
            while todo:
                x,y = here = todo.popleft()
                if y not in gathered[x][role]:
                    gathered[x][role][y] = dict(raw=(p,j),origin=origin,eye=key[1],
                                                path=trace(key,here,prev))
                if role == 0 and x[1] >= 2 and x != origin and tags[x] != tags[origin]:
                    mode = "matches" if rows[x[0]][x[1]] == y else "mismatches"
                    pair = tuple(sorted((x, origin)))
                    reverse[mode].setdefault(pair, dict(source=origin, destination=x, transported=y,
                                                        path=trace(key, here, prev)))
                for destination,g in adj[x]:
                    if y not in op[g]:
                        continue
                    nxt = destination,op[g][y]
                    if nxt in prev:
                        continue
                    if len(prev) == CAP:
                        capped = True
                        continue
                    prev[nxt] = here,g
                    todo.append(nxt)
    failures = []
    maximum = [0,0]
    combined = None
    tail_witness = None
    for x,(tails,heads) in sorted(gathered.items()):
        if len(tails) > maximum[0]:
            tail_witness = dict(state=x, eyes=list(tails.values()))
        maximum = [max(maximum[0],len(tails)),max(maximum[1],len(heads))]
        if combined is None or len(tails)+len(heads)>combined["count"]:
            combined = dict(state=x,count=len(tails)+len(heads),
                            tails=sorted(tails),heads=sorted(heads))
        for y in sorted(tails.keys() & heads.keys()):
            failures.append(dict(state=x,eye=y,tail=tails[y],head=heads[y]))
    return dict(maximum_tail=maximum[0],maximum_head=maximum[1],
                maximum_combined=combined,tail_witness=tail_witness,conflicts=failures,capped=capped,
                reverse={k:list(v.values()) for k,v in reverse.items()},
                reverse_conflict=sorted(reverse["matches"].keys() & reverse["mismatches"].keys()))


def plant(b_head):
    # Heads A=0,C=2,B=b_head. A and C advance by one, B by two.
    # Only the counterfactual A->B repeats when b_head=6.
    heads = {"A":0,"C":2,"B":b_head}
    updates = {"A":1,"C":1,"B":2}
    words = {"a":"CCCCCCACCCCCCC","b":"CCCCCCCCCCCCCC","c":"CCCCCCCBCCCCCC"}
    rows = {}
    for p,word in words.items():
        s=0
        row=[0,0]
        for w in word:
            row.append((s+heads[w])%7)
            s=(s+updates[w])%7
        assert all(x!=y for x,y in zip(row[2:],row[3:]))
        rows[p]=row
    tied = [(("before",i),(("b",i),("c",i))) for i in range(2,9)]
    tied += [(("after",i),(("a",i),("b",i))) for i in range(9,16)]
    result = screen(rows,tied,False)
    assert bool(result["conflicts"]) == (b_head == 6)
    return dict(conflicts=result["conflicts"], maxima=(result["maximum_tail"],result["maximum_head"]))


def main():
    controls = {"disjoint":plant(5),"collision":plant(6)}
    rows=json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    assert all(x!=y for row in rows.values() for x,y in zip(row,row[1:]))
    cases=[]
    cache={}
    for trim,gap,cab,shared in itertools.product(range(2),list(itertools.product((11,12),repeat=2)),
                                                 ((),REPEATS,tuple(range(24))),(False,True)):
        tied=build(trim,15,gap,cab)
        if shared:
            tied+=start_ties(rows)
        key=tuple(tied),shared
        if key not in cache:
            cache[key]=screen(rows,tied,shared)
        r=cache[key]
        cases.append(dict(trim=trim,gaps=gap,caboose=len(cab),shared=shared,analysis=list(cache).index(key)))
        if gap==(11,11):
            print(trim,len(cab),shared,len(r["conflicts"]),r["maximum_tail"],
                  r["maximum_head"],r["maximum_combined"]["count"],
                  len(r["reverse"]["matches"]),len(r["reverse"]["mismatches"]),
                  len(r["reverse_conflict"]),flush=True)
    report=dict(hashes={p.name:digest(p) for p in (SOURCE,Path(__file__),HERE/"state_loops.py",
                                                  HERE/"word_closure.py",HERE/"NO_DOUBLE_PLAN.md")},
                coordinates="zero-based header-inclusive body destination",controls=controls,
                cases=cases,analyses=list(cache.values()))
    (HERE/"no_double.json").write_text(json.dumps(report,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()


