import itertools
import json
from collections import Counter
from pathlib import Path

from run import HERE, SOURCE, digest
from selected import policies
from total_affine import add, hull, observed, rank, span


def availability(states, ties, vector):
    routes = {(p, i): (states[p, i-1], s) for (p, i), s in states.items() if i >= 2}
    reached = {x for x, _ in routes.values()}
    visible = {x[:3] for x in states.values()}
    bank = vector if callable(vector) else lambda s: sum(a*b for a, b in zip(s, vector, strict=True)) % 5
    banks = {s: bank(s) for s in reached}
    classes = {i: list(g) for i, g in enumerate(ties)}
    occupied = {x for g in ties for x in g}
    for p in routes:
        if p not in occupied:
            classes[len(classes)] = [p]
    tree = {i: list(g) for i, g in classes.items()}
    touches = {}
    indexed = {}
    stack = list(classes)
    joins = 0

    def audit(node):
        if isinstance(node, list):
            return node, 0
        left, right, x, y = node
        a, n = audit(left)
        b, m = audit(right)
        assert x in reached and y[:3] in visible
        for group in (a, b):
            assert banks[x] in {banks[routes[p][0]] for p in group}
            rows = [(1, *routes[p][0], *routes[p][1]) for p in group]
            assert rank(rows) == rank(rows + [(1, *x, *y)])
        return a+b, n+m+1

    while stack:
        i = stack.pop()
        if i not in classes:
            continue
        group = classes[i]
        model = span(group, routes)
        if model is None:
            verified, used = audit(tree[i])
            assert verified == group
            bounds = [rank([(1, *routes[x][s]) for x in group]) for s in (0, 1)]
            bounds.append(rank([(1, *routes[x][0], *routes[x][1]) for x in group]))
            assert len(set(bounds)) > 1
            return dict(compatible=False, joins=joins, verified_joins=used,
                        failure=group, ranks=bounds)
        allowed = {banks[routes[p][0]] for p in group}
        indexed[i] = []
        match = None
        for x, y in hull(model):
            if banks.get(x) not in allowed or y[:3] not in visible:
                continue
            key = x, y[:3]
            j = touches.get(key)
            if j is not None and j != i:
                match = j, x, y
                break
            touches[key] = i
            indexed[i].append(key)
        if match is None:
            continue
        j, x, y = match
        joins += 1
        for key in indexed.pop(i) + indexed.pop(j):
            touches.pop(key, None)
        tree[i] = (tree[i], tree.pop(j), x, y)
        group.extend(classes.pop(j))
        stack.append(i)
    per_bank = Counter()
    for group in classes.values():
        per_bank.update({banks[routes[p][0]] for p in group})
    return dict(compatible=True, joins=joins, classes=len(classes),
                bank_class_counts=[per_bank[i] for i in sorted(set(banks.values()))])


def plant():
    # A shifts x by 1 in banks 0 and 3. B shifts x by h in banks 1 and 2.
    # The two affine actions collide at h=1, where only B is available.
    states = {}
    groups = []
    for code, levels in enumerate(((0, 3), (1, 2))):
        group = []
        for h in levels:
            p = str(h)
            states[p, 1] = (0, 0, 0, h)
            states[p, 2] = (1 if code == 0 else h, 0, 0, h)
            group.append((p, 2))
        groups.append(group)
    active = availability(states, groups, (0, 0, 0, 1))
    universal = availability(states, groups, (0, 0, 0, 0))
    assert active["compatible"] and not universal["compatible"]
    return dict(banked=active, universal=universal)


def main():
    calibration = plant()
    reference = HERE / "tracker.json"
    earlier = json.loads(reference.read_bytes())
    assert earlier["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = policies()
    choices = [tuple(int(i == j) for j in range(4)) for i in range(4)]
    projective = [x for x in itertools.product(range(5), repeat=4)
                  if next((v for v in x if v), 0) == 1]
    assert len(projective) == 156
    result = []
    detail = {}
    for name in ("joint_0_full_(11, 11)", "joint_0_repeat_(11, 11)"):
        section = next(r for r in earlier["actual"] if r["cases"][0] == name)
        settings = []
        for d in section["details"]:
            for phase in d["outcomes"]:
                for p in phase["survivors"]:
                    st = observed(rows, d["chart"], phase["a"], p["weights"])
                    outcomes = [availability(st, ties[name], v) for v in choices]
                    settings.append(dict(chart=d["chart"], a=phase["a"], weights=p["weights"],
                                         outcomes=outcomes))
        assert len(settings) == section["survivors"]
        print(name, len(settings), [sum(r["outcomes"][i]["compatible"] for r in settings)
                                  for i in range(4)], flush=True)
        example = observed(rows, (0, 1, 3, 2, 4), 1, (0, 0, 1, 1))
        extra = [dict(bank=v, **availability(example, ties[name], v)) for v in projective]
        detail[name] = extra
        print("example banks", sum(r["compatible"] for r in extra), flush=True)
        result.append(dict(policy=name, settings=settings))
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, reference, Path(__file__), HERE / "selected.py",
                           HERE / "total_affine.py", HERE / "BANK_AFFINE_PLAN.md")},
                  coordinates="zero-based header-inclusive body destination",
                  controls=calibration, coordinate_banks=choices, result=result, example=detail)
    (HERE / "bank_affine.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    main()

