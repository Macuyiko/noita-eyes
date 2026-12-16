import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "data/corpus.json"
REPEATS = (0, 1, 2, 4, 5, 7, 8, 10, 12, 17)
GAPS = list(itertools.product((11, 12), repeat=2))
COPIES = (("E2", 45), ("E2", 80), ("W1", 40), ("W1", 70))
TRIALS = 1024


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def passage_maps(rows, gaps, offsets):
    copies = []
    for k, (panel, start) in enumerate(COPIES):
        copies.append([rows[panel][start + t + 2 * (k >= 2 and t >= gaps[k - 2])]
                       for t in offsets])
    output = [sorted(set(zip(copies[0], c))) for c in copies[1:]]
    for edges in output:
        assert len(edges) == len({x for x, _ in edges}) == len({y for _, y in edges})
    return output


def score(maps, fibers):
    return [sum((fibers[x] == fibers[u]) != (fibers[y] == fibers[v])
                for (x, y), (u, v) in itertools.combinations(edges, 2))
            for edges in maps]


def direct(maps, fibers):
    for edges in maps:
        transport = {(fibers[x], fibers[y]) for x, y in edges}
        if len(transport) != len({x for x, _ in transport}):
            return False
        if len(transport) != len({y for _, y in transport}):
            return False
    return True


def signatures(training):
    strata = {}
    for x in range(83):
        key = tuple((x in m, x in m.values()) for m in training)
        strata.setdefault(key, []).append(x)
    return list(strata.values())


def renamed(fibers, groups, rng):
    output = list(fibers)
    for g in groups:
        for x, y in zip(g, rng.sample(g, len(g)), strict=True):
            output[x] = fibers[y]
    return output


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    fit_path, exact_path = HERE / "result.json", HERE / "exact.json"
    fit = json.loads(fit_path.read_bytes())
    exact = json.loads(exact_path.read_bytes())
    assert fit["corpus_sha256"] == sha(SOURCE)
    assert exact["source_sha256"] == sha(fit_path)
    fibers = exact["joint"]["3"]["fibers"]
    training = [{int(k): v for k, v in m.items()} for m in fit["maps"]]
    assert direct([list(m.items()) for m in training], fibers)
    plant = [[(int(x), y) for x, y in m.items()] for m in fit["positive_maps"]]
    assert score(plant, [x // 12 for x in fit["positive_cells"]]) == [0] * len(plant)
    strata = signatures(training)
    result = {}
    for name, offsets in (("full", range(24)), ("repeat", REPEATS)):
        cases = [passage_maps(rows, g, offsets) for g in GAPS]
        actual = [score(maps, fibers) for maps in cases]
        assert all((sum(s) == 0) == direct(maps, fibers) for s, maps in zip(actual, cases))
        observed = min(map(sum, actual))
        controls = {}
        for mode, groups in (("global", [list(range(83))]), ("stratified", strata)):
            rng = random.Random(57803)
            values = []
            for _ in range(TRIALS):
                control_fibers = renamed(fibers, groups, rng)
                values.append(min(sum(score(maps, control_fibers)) for maps in cases))
            controls[mode] = dict(minimum=min(values), median=sorted(values)[TRIALS // 2],
                                  at_least_as_good=sum(v <= observed for v in values),
                                  exact=sum(v == 0 for v in values))
        result[name] = dict(actual=actual, best=observed, controls=controls)
    receipt = dict(hashes={p.name: sha(p) for p in (SOURCE, fit_path, exact_path,
                                                    Path(__file__), HERE / "FORECAST_PLAN.md")},
                   coordinates="zero-based, header-inclusive, normalized offsets separately",
                   gaps=GAPS, copies=COPIES, repeat_offsets=REPEATS, trials=TRIALS,
                   strata_sizes=sorted(map(len, strata)), results=result)
    (HERE / "forecast.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

