"""Necessary repeated-input tests independent of the input names on each transition."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
corpus = here.parent / "data/corpus.json"
charts = here / "rare_state_balance.json"
panel = json.loads(corpus.read_bytes())["full"]["E2"]

def clashes(a, b):
    # A single input is a permutation, and has exactly one output per source.
    s, c, t = a
    u, d, v = b
    return (s == u) != (t == v) or (s == u and c != d)

assert not clashes((0, 10, 1), (1, 10, 0))
assert not clashes((0, 10, 1), (0, 10, 1))
assert clashes((0, 10, 1), (0, 20, 1))
assert clashes((0, 10, 1), (1, 20, 1))

def largest_partial(pairs):
    # Each connected component needs a single input. A conflict yields a path
    # of ties; at least one path edge must go, which gives exact branching.
    best = set()
    def visit(active):
        nonlocal best
        if len(active) <= len(best):
            return
        graph = {}
        for i in active:
            a, b = pairs[i]
            graph.setdefault(a, []).append((b, i))
            graph.setdefault(b, []).append((a, i))
        for start in graph:
            queue = [(start, [])]
            seen = {start}
            for node, path in queue:
                if clashes(start, node):
                    for i in path:
                        visit(active - {i})
                    return
                for nxt, i in graph[node]:
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append((nxt, path + [i]))
        best = active
    visit(set(range(len(pairs))))
    return sorted(best)
reports = []
for item in json.loads(charts.read_bytes())["results"]:
    machine = item["table"]
    s = machine["root"]
    trace = []
    for c in panel:
        t = machine["table"][s][str(c)]
        trace.append((s, c, t))
        s = t
    pairs = list(zip(trace[39:71], trace[74:106]))
    bad = [i for i, (a, b) in enumerate(pairs) if clashes(a, b)]
    best = largest_partial(pairs)
    reports.append(dict(index=item["index"], maximum_partial=len(best), compatible_offsets=best, forced_differences=bad,
                        first_edges=pairs[bad[0]] if bad else None))
out = dict(coords="E2 raw0 including header, offsets relative to [39,71) and [74,106)",
           hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in (corpus, charts, Path(__file__))}, reports=reports)
(here/"rare_state_e2_edges.json").write_text(json.dumps(out, indent=2))
print(sorted((len(x["forced_differences"]),x["index"]) for x in reports))
print(reports[0])
print(sorted((x["maximum_partial"], x["index"]) for x in reports))
