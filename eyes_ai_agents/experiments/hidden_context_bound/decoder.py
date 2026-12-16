import itertools
import json
from collections import defaultdict
from pathlib import Path

from pysat.solvers import Minisat22

from run import COPIES, HERE, REPEATS, SOURCE, WINDOWS, digest, partition


def previous(x):
    return x[0], x[1] - 1


def edges(rows):
    return [(p, i) for p, row in rows.items() for i in range(1, len(row))]


def repair(rows, tied, necessary):
    positions = [(p, i) for p, row in rows.items() for i, eye in enumerate(row)
                 if eye in necessary]
    variables = {x: i for i, x in enumerate(positions, 1)}
    lookup = {(p, i): eye for p, row in rows.items() for i, eye in enumerate(row)}
    clauses = set()

    def add_rule(a, b, symmetric):
        locations = sorted(set((*a, *b)) & variables.keys())
        for bits in itertools.product((0, 1), repeat=len(locations)):
            state = dict(zip(locations, bits))
            def equal(pair):
                x, y = pair
                return lookup[x] == lookup[y] and state.get(x, 0) == state.get(y, 0)

            before, after = equal(a), equal(b)
            if (before and not after) or (symmetric and after and not before):
                clauses.add(tuple(variables[x] * (1 - 2 * bit)
                                  for x, bit in zip(locations, bits)))

    for c in tied:
        for a, b in itertools.combinations(c, 2):
            add_rule((previous(a), previous(b)), (a, b), True)
    bins = defaultdict(list)
    for x in edges(rows):
        bins[lookup[previous(x)], lookup[x]].append(x)
    for group in bins.values():
        for a, b in itertools.combinations(group, 2):
            add_rule((previous(a), previous(b)), (a, b), False)
    with Minisat22(bootstrap_with=sorted(clauses)) as solver:
        solver.conf_budget(100000)
        outcome = solver.solve_limited()
        if outcome is not True:
            return outcome, []
        positive = {v for v in solver.get_model() if v > 0}
    return True, [x for x, v in variables.items() if v in positive]


def table(rows, tied, second):
    all_edges = edges(rows)
    def state(x):
        return rows[x[0]][x[1]], int(x in second)

    decoder_bins = defaultdict(list)
    for x in all_edges:
        decoder_bins[state(previous(x)), state(x)[0]].append(x)
    for group in decoder_bins.values():
        if len({state(x) for x in group}) > 1:
            return dict(split=[group, [state(x) for x in group]])

    code_groups = list(partition(list(tied) + list(decoder_bins.values())))
    covered = {x for group in code_groups for x in group}
    code_groups.extend((x,) for x in all_edges if x not in covered)
    src = defaultdict(set)
    dst = defaultdict(set)
    routes = []
    for code, group in enumerate(code_groups):
        trans = {(state(previous(x)), state(x)) for x in group}
        if len(trans) != len({a for a, _ in trans}) or len(trans) != len({b for _, b in trans}):
            return dict(nonpermutation=group)
        routes.append(trans)
        for a, b in trans:
            src[a].add(code)
            dst[b].add(code)
    neighbors = [set() for _ in routes]
    for cliques in (src, dst):
        for clique in cliques.values():
            for code in clique:
                neighbors[code].update(clique - {code})
    colors = {}
    while len(colors) < len(routes):
        code = max((c for c in range(len(routes)) if c not in colors),
                   key=lambda c: (len({colors[n] for n in neighbors[c] if n in colors}),
                                  len(neighbors[c]), -c))
        occupied = {colors[n] for n in neighbors[code] if n in colors}
        colors[code] = next(k for k in itertools.count() if k not in occupied)
    decode, forward, inverse = {}, {}, {}
    for group, code in zip(code_groups, range(len(code_groups)), strict=True):
        for x in group:
            a, b = state(previous(x)), state(x)
            color = colors[code]
            assert decode.setdefault((a, b[0]), (color, b)) == (color, b)
            assert forward.setdefault((a, color), b) == b
            assert inverse.setdefault((color, b), a) == a
    text = {}
    for p, row in rows.items():
        a = state((p, 0))
        text[p] = []
        for i, eye in enumerate(row[1:], 1):
            color, b = decode[a, eye]
            assert forward[a, color] == b == state((p, i))
            text[p].append(color)
            a = b
    assert all(len({text[p][i - 1] for p, i in c}) == 1 for c in tied)
    return dict(codes=len(set(colors.values())), lower_bound=max(
                    (len(c) for c in itertools.chain(src.values(), dst.values())), default=0),
                text=text, observed_routes=len(decode), code_groups=len(code_groups))


def inputs():
    cases = {}
    for trim in (0, 1):
        regular = [[(a, i + k), (b, j + k)]
                   for a, i, b, j, n in WINDOWS for k in range(trim, n)]
        cases[f"windows_{trim}"] = partition(regular)
        for gaps in itertools.product((11, 12), repeat=2):
            for name, offsets in (("full", range(24)), ("repeat", REPEATS)):
                caboose = [[(p, i + k + 2 * (c >= 2 and k >= gaps[c - 2]))
                            for c, (p, i) in enumerate(COPIES)] for k in offsets]
                cases[f"{trim}_{name}_{gaps}"] = partition(regular + caboose)
    return cases


def main():
    source = HERE / "result.json"
    original = json.loads(source.read_bytes())
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert original["hashes"]["corpus.json"] == digest(SOURCE)
    assert sum(map(len, rows.values())) == 1036
    toy = {"a": [0, 1, 2, 0, 2, 1], "b": [1, 2, 0, 1, 0, 2]}
    tied = tuple((("a", i), ("b", i)) for i in range(1, 6))
    good = table(toy, tied, set())
    assert good["codes"] == good["lower_bound"] == 2
    assert "split" in table({"a": [0, 1], "b": [0, 1]}, (), {("b", 1)})
    shared = rows["E1"][29:33]
    assert shared == rows["W1"][29:33] == [81, 21, 19, 0]
    assert rows["E1"][33] != rows["W1"][33]
    cases = inputs()
    results = []
    for old in original["results"]:
        names = [name for name in old["cases"] if name in cases]
        if not names:
            continue
        ties = cases[names[0]]
        assert all(cases[n] == ties for n in names)
        fixed = set(map(tuple, old["binary_necessary_eyes"]["second_context_positions"]))
        first = table(rows, ties, fixed)
        result = dict(cases=names, frozen=first)
        if "codes" not in first:
            outcome, second = repair(rows, ties, {int(eye) for eye in old["by_eye"]})
            result.update(repair_status=outcome, repaired_positions=second)
            if outcome is True:
                result["repaired"] = table(rows, ties, set(second))
        if result.get("repair_status") is False:
            assert all({("E1", 33), ("W1", 33)} <= set(c) for c in ties if ("E1", 33) in c)
            assert any({("E1", 33), ("W1", 33)} <= set(c) for c in ties)
            necessary = {int(eye) for eye in old["by_eye"]}
            assert set(shared[1:]) <= necessary and shared[0] not in necessary
            outcome, second = repair(rows, ties, necessary | {shared[0]})
            result.update(extended_status=outcome, extended_positions=second)
            if outcome is True:
                result["extended"] = table(rows, ties, set(second))
        results.append(result)
        print(names, first.get("codes"), result.get("repair_status"),
              {k: v for k, v in result.get("extended", result.get("repaired", first)).items()
               if k in ("codes", "lower_bound", "split", "nonpermutation")})
    record = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, source, Path(__file__), HERE / "run.py", HERE / "DECODER_PLAN.md")},
                  coordinates="zero-based, header-inclusive, destination",
                  controls=good, results=results)
    (HERE / "decoder.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

