import itertools
import json
import random
from collections import defaultdict
from pathlib import Path

from run import CHARTS, HERE, SOURCE, digest
from selected import policies


def add(a, b, q=1):
    return tuple((x+q*y) % 5 for x, y in zip(a, b, strict=True))


def observed(rows, chart, a, weights):
    states = {}
    for p, row in rows.items():
        h = 0
        for i, eye in enumerate(row[1:], 1):
            x = (chart[eye//25], chart[eye//5 % 5], chart[eye % 5])
            states[p, i] = x + (h,)
            h = (a*h+sum(u*v for u, v in zip(weights, (*x, 1), strict=True))) % 5
    return states


def span(group, routes):
    a0, b0 = routes[group[0]]
    pivots = {}
    for pos in group[1:]:
        a, b = routes[pos]
        x, y = add(a, a0, -1), add(b, b0, -1)
        for j in sorted(pivots):
            u, v = pivots[j]
            if x[j]:
                y = add(y, v, -x[j])
                x = add(x, u, -x[j])
        if not any(x):
            if any(y):
                return None
            continue
        j = next(i for i, t in enumerate(x) if t)
        c = pow(x[j], -1, 5)
        pivots[j] = (tuple(c*t % 5 for t in x), tuple(c*t % 5 for t in y))
    dest = {(0, 0, 0, 0)}
    for _, y in pivots.values():
        if y in dest:
            return None
        dest = {add(x, y, c) for x in dest for c in range(5)}
    return a0, b0, list(pivots.values())


def hull(model):
    a0, b0, directions = model
    output = [(a0, b0)]
    for x, y in directions:
        output = [(add(a, x, c), add(b, y, c)) for a, b in output for c in range(5)]
    return output


def check_merge(routes, a, b, witness, group_a, group_b):
    # Independently express the collision point as an affine combination of
    # each class's raw observed routes. Only called for retained certificates.
    target_x, target_y = witness
    for group in (group_a, group_b):
        states = {routes[group[0]]}
        p, q = routes[group[0]]
        for pos in group[1:]:
            r, s = routes[pos]
            dx, dy = add(r, p, -1), add(s, q, -1)
            states = {(add(x, dx, k), add(y, dy, k))
                      for x, y in states for k in range(5)}
        assert (target_x, target_y) in states


def rank(vectors):
    rows = [list(v) for v in vectors]
    pivot = 0
    for j in range(len(rows[0])):
        k = next((i for i in range(pivot, len(rows)) if rows[i][j] % 5), None)
        if k is None:
            continue
        rows[pivot], rows[k] = rows[k], rows[pivot]
        base = rows[pivot]
        for i in range(pivot+1, len(rows)):
            c = rows[i][j]*pow(base[j], -1, 5) % 5
            rows[i] = [(x-c*y) % 5 for x, y in zip(rows[i], base, strict=True)]
        pivot += 1
    return pivot


def audit_tree(tree, routes, source_states, eyes):
    if isinstance(tree, list):
        return tree, 0
    a, b, x, y = tree
    left, n = audit_tree(a, routes, source_states, eyes)
    right, m = audit_tree(b, routes, source_states, eyes)
    assert x in source_states and y[:3] in eyes
    for group in (left, right):
        base = [(1, *routes[z][0], *routes[z][1]) for z in group]
        assert rank(base) == rank(base + [(1, *x, *y)])
    return left+right, n+m+1

def closure(states, tied, universal=False, audit=False):
    routes = {(p, i): (states[p, i-1], state)
              for (p, i), state in states.items() if i >= 2}
    source_states = {x for x, _ in routes.values()}
    eyes = {s[:3] for s in states.values()}
    if universal:
        source_states = set(itertools.product(range(5), repeat=4))
        eyes = {s[:3] for s in source_states}
    classes = {i: list(g) for i, g in enumerate(tied)}
    base = set().union(*(set(g) for g in tied))
    for pos in routes:
        if pos not in base:
            classes[len(classes)] = [pos]
    trees = {i: list(g) for i, g in classes.items()}
    index = {}
    trail = []
    pending = list(classes)
    cache = {}
    while pending:
        gid = pending.pop()
        if gid not in classes:
            continue
        group = classes[gid]
        model = span(group, routes)
        if model is None:
            audited_group, joins = audit_tree(trees[gid], routes, source_states, eyes)
            assert audited_group == group
            left = [(1, *routes[z][0]) for z in group]
            right = [(1, *routes[z][1]) for z in group]
            joint = [(1, *routes[z][0], *routes[z][1]) for z in group]
            ranks = list(map(rank, (left, right, joint)))
            assert len(set(ranks)) > 1
            return dict(compatible=False, merges=len(trail), failure=group, ranks=ranks,
                        audited_joins=joins, trail=trail if audit else None)
        points = cache[gid] = []
        if not model[-1]:
            possibilities = [(model[0], model[1])]
        else:
            possibilities = hull(model)
        match = None
        for x, y in possibilities:
            if x not in source_states or y[:3] not in eyes:
                continue
            k = x, y[:3]
            other = index.get(k)
            if other is not None and other != gid:
                match = other, k, y
                break
            index[k] = gid
            points.append(k)
        if match is None:
            continue
        other, (x, _), y = match
        # The tracked hidden coordinate is an affine function of the
        # source; same source and visible output therefore fix all of y.
        if audit:
            check_merge(routes, gid, other, (x, y), group, classes[other])
        trail.append((gid, other, x, y))
        for z in cache.pop(gid) + cache.pop(other):
            index.pop(z, None)
        trees[gid] = (trees[gid], trees.pop(other), x, y)
        group.extend(classes.pop(other))
        pending.append(gid)
    return dict(compatible=True, merges=len(trail), remaining_classes=len(classes))


def plant():
    rng = random.Random(599)
    rows = {}
    for p in ("a", "b", "c"):
        x, y, z, h = 1, 0, 3, 0
        rows[p] = [28, 28]
        for i in range(2, 30):
            u = rng.randrange(1, 5) if i < 6 else 1+i%4
            x, y, z, h = ((x+u)%5, (y+h)%5, (z+u*x)%5, (3*h+z+1)%5)
            rows[p].append(25*x+5*y+z)
    states = observed(rows, CHARTS[0], 3, (0, 0, 1, 1))
    tied = tuple(tuple((p, i) for p in rows) for i in range(6, 30))
    result = closure(states, tied, universal=True, audit=True)
    assert result["compatible"]
    return result


def main():
    positive = plant()
    source = HERE / "tracker.json"
    previous = json.loads(source.read_bytes())
    assert previous["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = policies()
    result = []
    example = None
    for item in previous["actual"]:
        name = item["cases"][0]
        if "(11, 11)" not in name or not name.startswith("joint_"):
            continue
        records = []
        first_bad = None
        for chart in item["details"]:
            for f in chart["outcomes"]:
                for k in f["survivors"]:
                    a, w = f["a"], k["weights"]
                    states = observed(rows, chart["chart"], a, w)
                    answer = closure(states, cases[name])
                    if not answer["compatible"] and first_bad is None:
                        first_bad = closure(states, cases[name], audit=True)
                    if example is None and name == "joint_0_full_(11, 11)" and (
                        chart["chart"], a, w) == ([0, 1, 3, 2, 4], 1, [0, 0, 1, 1]):
                        example = closure(states, cases[name], universal=True, audit=True)
                    records.append(dict(chart=chart["chart"], a=a, weights=w, **answer))
        assert len(records) == item["survivors"]
        result.append(dict(name=name, results=records, first_failure_audit=first_bad))
        print(name, len(records), sum(x["compatible"] for x in records), flush=True)
    assert example is not None
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, Path(__file__), HERE / "selected.py",
                           HERE / "TOTAL_AFFINE_PLAN.md")},
                  coordinates="zero-based header-inclusive body destination",
                  positive=positive, example_universal=example, results=result)
    (HERE / "total_affine.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                             encoding="utf-8")


if __name__ == "__main__":
    main()

