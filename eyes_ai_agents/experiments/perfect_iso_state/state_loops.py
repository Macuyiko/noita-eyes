import itertools
import json
from collections import defaultdict, deque
from pathlib import Path

from word_closure import COPIES, HERE, REPEATS, SOURCE, build, digest, graph

CAP = 50000


def invert(word):
    return tuple(-x for x in reversed(word))


def reduced(word):
    out = []
    for x in word:
        if not x:
            continue
        if out and out[-1] == -x:
            out.pop()
        else:
            out.append(x)
    while len(out) > 1 and out[0] == -out[-1]:
        out = out[1:-1]
    return tuple(out)


def runs(rows, ties):
    tags, _ = graph(rows, ties)
    buckets = defaultdict(list)
    for x, k in tags.items():
        buckets[k].append(x)
    result = []
    for group in buckets.values():
        for (a, i), (b, j) in itertools.combinations(sorted(group), 2):
            if i < 1 or j < 1:
                continue
            if i > 1 and j > 1 and tags[a, i-1] == tags[b, j-1]:
                continue
            k = 0
            while i+k < len(rows[a]) and j+k < len(rows[b]) and tags[a, i+k] == tags[b, j+k]:
                k += 1
            result.append((a, i, b, j, k))
    return sorted(result)


def start_ties(rows):
    out = []
    for a, b in itertools.combinations(rows, 2):
        for i, (x, y) in enumerate(zip(rows[a][2:], rows[b][2:]), 2):
            if x != y:
                break
            out.append((("reset", i), ((a, i), (b, i))))
    return out


def state_graph(rows, run, shared):
    edges = []
    maps = {}
    for k, (a, i, b, j, n) in enumerate(run, 1):
        raw = list(zip(rows[a][i:i+n], rows[b][j:j+n], strict=True))
        m = dict(raw)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x, y in raw)
        maps[k] = m
        for t in range(-1, n):
            edges.append(((a, i+t), (b, j+t), k))
    if shared:
        a = next(iter(rows))
        edges.extend(((a, 1), (b, 1), 0) for b in rows if b != a)
    return edges, maps


def identities(edges):
    links = defaultdict(list)
    for a, b, g in edges:
        links[a].append((b, g))
        links[b].append((a, -g))
    paths = {}
    equations = {}
    for root in sorted(links):
        if root in paths:
            continue
        paths[root] = []
        queue = [root]
        while queue:
            a = queue.pop()
            for b, g in links[a]:
                edge = (a, b, g)
                if b not in paths:
                    paths[b] = paths[a] + [edge]
                    queue.append(b)
                else:
                    cycle = paths[a] + [edge] + [(y, x, -h) for x, y, h in reversed(paths[b])]
                    word = reduced(x[2] for x in cycle)
                    if word:
                        word = min(word, invert(word))
                        equations.setdefault(word, cycle)
    return dict(sorted(equations.items()))


def close(initial, equations, alphabet):
    maps = {i: dict(m) for i, m in initial.items()}
    maps.update({-i: {b:a for a,b in m.items()} for i,m in initial.items()})
    trace = []
    terminal = None

    def propose(w, x):
        y = x
        for i, g in enumerate(w):
            if y not in maps[g]:
                break
            y = maps[g][y]
        else:
            return None if x == y else ("closed", x, y)
        end = x
        for g in reversed(w[i+1:]):
            if end not in maps[-g]:
                return None
            end = maps[-g][end]
        if end in maps[-w[i]]:
            return "injectivity", w[i], y, end, maps[-w[i]][end]
        return "add", w[i], y, end

    while len(trace) < CAP:
        any_change = False
        for w in equations:
            for x in alphabet:
                r = propose(w, x)
                if r is None:
                    continue
                if r[0] != "add":
                    terminal = (w, x, r)
                    break
                _, g, y, z = r
                maps[g][y] = z
                maps[-g][z] = y
                trace.append((w, x, g, y, z))
                any_change = True
                if len(trace) == CAP:
                    break
            if terminal or len(trace) == CAP:
                break
        if terminal or not any_change:
            break
    # Replay the recorded proof independently using known forward and
    # reverse segments; missing edges are installed in proof order.
    checked = {i: dict(m) for i, m in initial.items()}
    checked.update({-i: {y:x for x,y in m.items()} for i,m in initial.items()})
    for w, start, g, y, z in trace:
        split = [i for i, op in enumerate(w) if op == g]
        valid = False
        for i in split:
            l, r = start, start
            for h in w[:i]:
                l = checked[h].get(l)
            for h in reversed(w[i+1:]):
                r = checked[-h].get(r)
            if (l, r) == (y, z) and y not in checked[g] and z not in checked[-g]:
                valid = True
                break
        assert valid
        checked[g][y] = z
        checked[-g][z] = y
    assert maps == checked
    if terminal:
        w, x, info = terminal
        assert propose(w, x) == info
    return dict(derived=trace, failure=terminal, capped=len(trace)==CAP)


def controls():
    # A six-state regular S3 machine, with visible action on three eyes.
    perms = list(itertools.permutations(range(3)))
    moves = [(1,0,2), (1,2,0)]
    word = (0,1,1,0,1,0,0,1)
    rows = {}
    states = {}
    for p, a in zip(("a","b","c"), (perms[0],perms[2],perms[4])):
        state = a
        rows[p] = [state[0], state[1]]
        states[p] = {1: state}
        for k, step in enumerate(word, 2):
            m = moves[step]
            rows[p].append(state[step])
            state = tuple(state[i] for i in m)
            states[p][k] = state
    rr = [("a",2,"b",2,len(word)),("b",2,"c",2,len(word)),
          ("a",2,"c",2,len(word))]
    edges, maps = state_graph(rows, rr, False)
    eq = identities(edges)
    assert eq and close(maps, eq, range(3))["failure"] is None
    bad = close({1:{0:1},2:{1:2}}, {(1,2):[]}, range(3))
    assert bad["failure"]
    return dict(plant_relations=len(eq), negative=bad["failure"])


def main():
    calibration = controls()
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    results = []
    cache = {}
    for trim, gap, cab, shared in itertools.product(range(2), list(itertools.product((11,12),repeat=2)),
                                                    ((), REPEATS, tuple(range(24))), (False, True)):
        tied = build(trim,15,gap,cab)
        if shared:
            tied += start_ties(rows)
        run = runs(rows,tied)
        key = tuple(run), shared
        if key not in cache:
            edges,maps=state_graph(rows,run,shared)
            eq=identities(edges)
            for w, walk in eq.items():
                assert walk[0][0] == walk[-1][1]
                assert all(a[1] == b[0] for a,b in zip(walk,walk[1:]))
                assert min((r:=reduced(x[2] for x in walk)),invert(r)) == w
            cache[key] = dict(runs=run, identities=[dict(word=w, walk=v) for w,v in eq.items()],
                              **close(maps,eq,range(83)))
        results.append(dict(trim=trim,gaps=gap,caboose=len(cab),shared=shared,
                            analysis=list(cache).index(key)))
    analyses=list(cache.values())
    for x in results:
        if x["gaps"]!=(11,11):
            continue
        r=analyses[x["analysis"]]
        print(x["trim"], x["caboose"],x["shared"],len(r["runs"]),len(r["identities"]),
              len(r["derived"]),r["failure"])
    receipt=dict(hashes={p.name:digest(p) for p in (SOURCE,Path(__file__),HERE/"word_closure.py",
                                                  HERE/"STATE_LOOPS_PLAN.md")},
                 coordinates="zero-based header-inclusive output positions, state after position",
                 controls=calibration,cases=results,analyses=analyses)
    (HERE/"state_loops.json").write_text(json.dumps(receipt,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
