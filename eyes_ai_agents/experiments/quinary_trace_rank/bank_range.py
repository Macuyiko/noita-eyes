import itertools
import json
from pathlib import Path

from run import HERE, SOURCE, digest
from selected import policies
from total_affine import hull, observed, rank, span


def escape(states, ties, coords, chart):
    routes = {(p, i): (states[p, i-1], s) for (p, i), s in states.items() if i >= 2}
    reached = {x for x, _ in routes.values()}
    eyes = {s[:3] for s in states.values()}
    bank = lambda s: tuple(s[i] for i in coords)
    inverse = {c:i for i, c in enumerate(chart)}
    for group in ties:
        allowed = {bank(routes[pos][0]) for pos in group}
        model = span(group, routes)
        assert model is not None
        for x, y in hull(model):
            if x not in reached or bank(x) not in allowed or y[:3] in eyes:
                continue
            matrix = [(1, *routes[z][0], *routes[z][1]) for z in group]
            assert rank(matrix) == rank(matrix + [(1, *x, *y)])
            new_eye = sum(v*inverse[c] for v, c in zip((25, 5, 1), y))
            return dict(group=group, source=x, target=y, new_eye=new_eye)
    return None


def plant():
    z = list(itertools.product(range(5), repeat=3))
    states = {}
    group = []
    for i, (a, b, c) in enumerate(z):
        p = str(i)
        states[p, 1] = (a, b, c, 0)
        states[p, 2] = ((a+1) % 5, b, c, 0)
        group.append((p, 2))
    assert escape(states, [group], (0, 1, 2), range(5)) is None
    return True


def main():
    source = HERE / "visible_bank.json"
    prior = json.loads(source.read_bytes())
    assert prior["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = policies()
    result = []
    for item in prior["results"]:
        name = item["policy"]
        outcomes = []
        for r in item["visible"]:
            if not r["compatible"]:
                continue
            states = observed(rows, r["chart"], r["a"], r["weights"])
            first = escape(states, ties[name], (0, 1, 2), r["chart"])
            outcomes.append(dict(chart=r["chart"], a=r["a"], weights=r["weights"], escape=first))
        chart = (0, 1, 3, 2, 4)
        state = observed(rows, chart, 1, (0, 0, 1, 1))
        example = [dict(coordinates=r["coordinates"],
                        escape=escape(state, ties[name], r["coordinates"], chart))
                   for r in item["example"] if r["compatible"]]
        print(name, sum(r["escape"] is not None for r in outcomes), "/", len(outcomes),
              [(r["coordinates"], r["escape"] is not None) for r in example])
        result.append(dict(policy=name, outcomes=outcomes, example=example))
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, Path(__file__), HERE / "total_affine.py",
                           HERE / "BANK_RANGE_PLAN.md")},
                  coordinates="zero-based header-inclusive body destination",
                  positive=plant(), results=result)
    (HERE / "bank_range.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    main()
