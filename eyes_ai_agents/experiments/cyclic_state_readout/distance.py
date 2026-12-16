import itertools
import json
import math
import random
import sys
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, digest
from selected import policies


def distance(sets):
    graph = defaultdict(set)
    for group in sets:
        for x in group:
            graph[x].update(set(group) - {x})
    best = dict(lower_bound=max(map(len, sets)), source=None)
    saturation = None
    for x, neighbors in sorted(graph.items()):
        if len(neighbors) == 12:
            full = [set(g) for g in sets if x in g and len(g) == 4]
            for a, b in itertools.combinations(full, 2):
                if a != b and len(a & b) >= 2:
                    saturation = dict(eye=x, neighbors=sorted(neighbors), first=sorted(a), second=sorted(b))
                    break
        d = {x: 0}
        todo = deque([x])
        while todo:
            z = todo.popleft()
            for y in sorted(graph[z]):
                if y not in d:
                    d[y] = d[z]+1
                    todo.append(y)
        for r in range(1, max(d.values())+1):
            ball = sorted(y for y, k in d.items() if k <= r)
            bound = 1 + math.ceil((len(ball)-1)/(2*r))
            if bound > best["lower_bound"]:
                best = dict(lower_bound=bound, source=x, radius=r, ball=ball)
    if best["source"] is not None:
        x, r = best["source"], best["radius"]
        masks = {u: sum(1 << z for z in adj) for u, adj in graph.items()}
        active = 1 << x
        for _ in range(r):
            added = 0
            for u in graph:
                if active >> u & 1:
                    added |= masks[u]
            active |= added
        assert active == sum(1 << v for v in best["ball"])
    if saturation is not None:
        a, b = map(set, (saturation["first"], saturation["second"]))
        x = saturation["eye"]
        assert a in [set(s) for s in sets] and b in [set(s) for s in sets]
        assert len(a & b) >= 2 and len(graph[x]) == 12
    return dict(progression=best, arbitrary_four_excluded=saturation)


def plant():
    rng = random.Random(60102)
    q = rng.sample(range(83), 83)
    inverse = {v:k for k, v in enumerate(q)}
    checks = []
    for offset in ([0, 1, 2, 3], [0, 1, 3, 7], [0, 1, 2, 3, 4]):
        sets = [tuple(sorted(inverse[(s+d) % 83] for d in offset))
                for s in range(83)]
        data = distance(sets)
        assert data["arbitrary_four_excluded"] is None or len(offset) > 4
        if offset == list(range(len(offset))):
            assert data["progression"]["lower_bound"] <= len(offset)
        checks.append(data)
    return checks


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = {}
    for name, tied in policies().items():
        if not name.startswith(("long_", "joint_")):
            continue
        groups = tuple(sorted({tuple(sorted({rows[p][i] for p, i in g})) for g in tied}))
        cases.setdefault(groups, []).append(name)
    reports = []
    for groups, names in cases.items():
        result = distance(groups)
        reports.append(dict(policies=names, **result))
        print(names, result["progression"]["lower_bound"],
              result["arbitrary_four_excluded"] is not None)
    record = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "DISTANCE_PLAN.md",
                           HERE.parent / "quinary_trace_rank" / "selected.py")},
                  coordinates="zero-based header-inclusive output positions",
                  controls=plant(), results=reports)
    (HERE / "distance.json").write_text(json.dumps(record, separators=(",", ":"))+"\n",
                                          encoding="utf-8")


if __name__ == "__main__":
    main()
