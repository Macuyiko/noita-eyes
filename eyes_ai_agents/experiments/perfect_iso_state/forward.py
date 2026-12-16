import itertools
import json
from collections import defaultdict, deque
from pathlib import Path

from state_loops import build, close, graph, identities, runs, start_ties, state_graph
from word_closure import HERE, REPEATS, SOURCE, digest, scan

CAP = 20000


def transported(rows, tied, shared):
    r = runs(rows, tied)
    edges, maps = state_graph(rows, r, shared)
    eq = identities(edges)
    proof = close(maps, eq, range(83))
    if proof["failure"]:
        return dict(failure=proof["failure"], positive={}, negative={}, capped=proof["capped"])
    op = {g: dict(m) for g,m in maps.items()}
    op.update({-g:{y:x for x,y in m.items()} for g,m in maps.items()})
    for _, _, g, x, y in proof["derived"]:
        op[g][x] = y
        op[-g][y] = x
    op[0] = {x:x for x in range(83)}
    adjacency = defaultdict(list)
    for a,b,g in edges:
        adjacency[a].append((b,g))
        adjacency[b].append((a,-g))
    tags, _ = graph(rows, tied)
    positive, negative = {}, {}
    capped = proof["capped"]

    def next_step(x):
        return x[0], x[1]+1

    for a in sorted(adjacency):
        x = next_step(a)
        if x not in tags:
            continue
        eye = rows[x[0]][x[1]]
        key = a,eye
        todo = deque([key])
        parents = {key:None}
        while todo:
            b,y = todo.popleft()
            z = next_step(b)
            if z in tags and x != z and tags[x] != tags[z]:
                hit = y == rows[z[0]][z[1]]
                store = positive if hit else negative
                pair = tuple(sorted((x,z)))
                if pair not in store:
                    path = []
                    end = b,y
                    while parents[end] is not None:
                        source, g = parents[end]
                        path.append((source,end,g))
                        end = source
                    path.reverse()
                    assert end == key and path
                    for (p,u),(q,v),g in path:
                        assert (q,g) in adjacency[p] and op[g][u] == v
                    store[pair] = dict(source=x, target=z, transported=y, path=path)
            for b2,g in adjacency[b]:
                if y not in op[g]:
                    continue
                nxt = b2, op[g][y]
                if nxt in parents:
                    continue
                if len(parents) == CAP:
                    capped = True
                    continue
                parents[nxt] = ((b,y),g)
                todo.append(nxt)
    conflict = sorted(positive.keys() & negative.keys())
    return dict(positive=positive, negative=negative, conflict=conflict, capped=capped,
                runs=r, derived_count=len(proof["derived"]))


def run(rows, ties, shared):
    all_positive, all_negative = {}, {}
    frozen = None
    failure = None
    capped = False
    for step in range(20):
        evidence = transported(rows,ties,shared)
        p,n = evidence["positive"],evidence["negative"]
        capped |= evidence["capped"]
        all_positive.update(p)
        all_negative.update(n)
        if frozen is None:
            frozen = [len(p),len(n)]
        conflict = sorted(all_positive.keys() & all_negative.keys())
        if evidence.get("failure") or conflict:
            failure = dict(loop=evidence.get("failure"), conflict=conflict)
            break
        if not p:
            break
        ties = ties + [(("inferred", step), pair) for pair in sorted(p)]
        r,_ = scan(rows,ties)
        if r["failures"]:
            failure = dict(word=r["failures"][0])
            break
        tags,_ = graph(rows,ties)
        bad = next((x for x in all_negative if tags[x[0]] == tags[x[1]]),None)
        if bad is not None:
            failure = dict(closed_inequality=bad)
            break
    else:
        capped=True
    return dict(frozen=frozen,positive=list(all_positive.values()),negative=list(all_negative.values()),
                rounds=step+1,capped=capped,failure=failure)


def plant():
    # Regular shift state on four positions, output = state+input,
    # update = state+input. Both inputs decode uniquely at a state.
    rows = {}
    for name,s,word in (("a",0,[1,2,1,1,2]),("b",1,[1,2,1,1,1])):
        row=[0,s]
        for p in word:
            s=(s+p)%4
            row.append(s)
        rows[name]=row
    tied=[(("plant",0),(("a",i),("b",i))) for i in range(2,5)]
    r=run(rows,tied,False)
    assert any(x["source"]==("a",5) and x["target"]==("b",5) for x in r["positive"])
    assert any(x["source"]==("a",6) and x["target"]==("b",6) for x in r["negative"])
    assert not r["failure"]
    return dict(frozen=r["frozen"],positive=len(r["positive"]),negative=len(r["negative"]))


def main():
    known=plant()
    rows=json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    results=[]
    cache={}
    for trim,gaps,cab,shared in itertools.product(range(2),list(itertools.product((11,12),repeat=2)),
                                                  ((),REPEATS,tuple(range(24))),(False,True)):
        tied=build(trim,15,gaps,cab)
        if shared:
            tied+=start_ties(rows)
        key=tuple(tied),shared
        if key not in cache:
            cache[key]=run(rows,tied,shared)
        index=list(cache).index(key)
        results.append(dict(trim=trim,gaps=gaps,caboose=len(cab),shared=shared,analysis=index))
        if gaps==(11,11):
            r=cache[key]
            print(trim,len(cab),shared,r["frozen"],len(r["positive"]),len(r["negative"]),r["failure"])
    receipt=dict(hashes={p.name:digest(p) for p in (SOURCE,Path(__file__),HERE/"state_loops.py",
                                                   HERE/"word_closure.py",HERE/"FORWARD_PLAN.md")},
                 coordinates="zero-based header-inclusive next input destination",
                 plant=known,policies=results,analyses=list(cache.values()))
    (HERE/"forward.json").write_text(json.dumps(receipt,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

