import itertools
import json
import runpy
from math import comb, gcd
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent / "large_eye_orbits"


def inventories(size, orbit, flats, pair_degree):
    missing = 125 - orbit

    def visit(i, count, incidence, pairs, suffix):
        if i == 0:
            if incidence == pairs == 0 and size * count % orbit == 0:
                yield [count, *suffix]
            return
        weight = comb(i, 2)
        cap = min(count, incidence // i, pairs // weight if weight else flats)
        step = orbit // gcd(size - i, orbit)
        for n in range(0, cap + 1, step):
            yield from visit(i - 1, count - n, incidence - i * n,
                             pairs - weight * n, [n, *suffix])

    return list(visit(size, flats, missing * 31, comb(missing, 2) * pair_degree, []))


def certificate(base, maps, cap, colors):
    visible = base["focus"](maps, range(83))
    orbits, _ = base["pair_components"](maps, visible)
    indexed = {pair: i for i, part in enumerate(orbits) for pair in part}
    neighbors = {x: set() for x in visible}
    overflow = {}
    base["expand"].__globals__["CAP"] = cap
    for i, part in enumerate(orbits):
        if len(part) == 1:
            continue
        group = base["expand"](visible, orbits, indexed, i)
        if group:
            overflow[i] = group
            for a, b in part:
                neighbors[a].add(b)
                neighbors[b].add(a)
    clique = base["find_clique"](neighbors, colors + 1)
    return dict(component=visible, cap=cap, colors=colors, clique=clique,
                overflow=[[a, b, overflow[indexed[a, b]]] for a, b in
                          itertools.combinations(clique or [], 2)])


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    prior = (PRIOR / "result.json").read_bytes()
    source = PRIOR / "run.py"
    base = runpy.run_path(str(source))
    sha = base["sha"]
    record = json.loads(prior)
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    assert sha(raw) == record["corpus_sha256"]
    spans = record["spans"]
    cases = []
    for trim in (0, 1):
        maps = [base["map_from"](rows, spec, trim) for spec in spans]
        for indices, cap, colors in [((0, 1, 2, 4), 25, 4), ((0, 1, 2, 4), 20, 6),
                                     (tuple(range(8)), 20, 6)]:
            test = certificate(base, [maps[i] for i in indices], cap, colors)
            cases.append(dict(trim=trim, indices=indices, **test))
            print(trim, indices, cap, test["clique"])
        stutter = maps[4]
        print("stutter", trim, {a: b for a, b in stutter.items() if a != b})
    output = dict(corpus_sha256=sha(raw), prior_sha256=sha(prior),
                  helper_sha256=sha(source.read_bytes()), source_sha256=sha(Path(__file__).read_bytes()),
                  coordinates="zero-based, header-inclusive, half-open", prior_exposure=True,
                  spans=spans, planes100=inventories(25, 100, 155, 6),
                  lines120=inventories(5, 120, 775, 1), cases=cases)
    (HERE / "result.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
