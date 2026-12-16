import itertools
import json
import random
from pathlib import Path

from pysat.card import ITotalizer
from pysat.solvers import Cadical195

from run import HERE, SOURCE, digits, digest, fit, options, power

ENTRIES = 125
ROUNDS = 5


def minimize(edges, initial):
    assert all(power(a, ROUNDS, initial, True) == b for a, b in edges)
    table = [list(range(i*5+1, i*5+6)) for i in range(ENTRIES)]
    formula = []
    for row in table:
        formula.append(row)
        formula.extend([-a, -b] for a, b in itertools.combinations(row, 2))
    nvars = 5*ENTRIES
    for a, b in edges:
        selectors = []
        for partial in options(a, b, ROUNDS, True):
            nvars += 1
            selectors.append(nvars)
            formula.extend([-nvars, table[i][v]] for i, v in partial)
        formula.append(selectors)
    lo, hi = 0, sum(v != 0 for v in initial)
    key = list(initial)
    log = []
    with ITotalizer(lits=[-row[0] for row in table], ubound=hi, top_id=nvars) as totalizer:
        with Cadical195(bootstrap_with=formula + totalizer.cnf.clauses) as solver:
            while lo < hi and len(log) < 8:
                bound = hi - 1
                solver.set_phases([v if j == key[i] else -v
                                   for i, row in enumerate(table) for j, v in enumerate(row)])
                solver.conf_budget(20000)
                status = solver.solve_limited(assumptions=[-totalizer.rhs[bound]])
                log.append([bound, status])
                if status is None:
                    break
                if not status:
                    lo = bound + 1
                    break
                else:
                    truth = {v for v in solver.get_model() if v > 0}
                    key = [next(i for i, v in enumerate(row) if v in truth) for row in table]
                    hi = sum(v != 0 for v in key)
                    assert lo <= hi <= bound
    assert all(power(a, ROUNDS, key, True) == b for a, b in edges)
    return dict(lower=lo, upper=hi, key=key, trace=log)


def experiment(pairs, initial):
    seen = set(pairs[:22])
    reserve = sorted(set(pairs[22:])-seen)
    train = [(digits(x), digits(y)) for x, y in sorted(seen)]
    result = minimize(train, initial)
    key = result["key"]
    result["reserve_hits"] = sum(power(digits(x), ROUNDS, key, True) == digits(y)
                                 for x, y in reserve)
    result["reserve_size"] = len(reserve)
    return result


def plant(shape):
    rng = random.Random(59508)
    key = [0]*ENTRIES
    for i in rng.sample(range(ENTRIES), 8):
        key[i] = rng.randrange(1, 5)
    def numeric(v):
        a, b, c = v
        return 25*a + 5*b + c
    pool = [(x, numeric(power(digits(x), ROUNDS, key, True))) for x in range(83)]
    pool = [pair for pair in pool if pair[1] < 83]
    image = dict(zip(dict.fromkeys(shape), rng.sample(pool, len(set(shape))), strict=True))
    pairs = [image[x] for x in shape]
    train = [(digits(a), digits(b)) for a, b in sorted(set(pairs[:22]))]
    initial = fit(train, ROUNDS, True)
    assert initial["status"] == "fits"
    result = experiment(pairs, initial["key"])
    assert result["lower"] <= 8 and result["reserve_size"] == 7
    assert all(power(digits(a), ROUNDS, key, True) == digits(b) for a, b in pairs)
    # A nonzero initial fit must establish a positive minimum when the
    # zero table does not realize even this one transition.
    negative = [((0, 0, 0), (1, 0, 0))]
    trial = fit(negative, ROUNDS, True)
    assert trial["status"] == "fits"
    bad = minimize(negative, trial["key"])
    assert bad["lower"] == bad["upper"] == 1
    return dict(key=key, result=result, negative=bad)


def main():
    prior = HERE / "result.json"
    data = json.loads(prior.read_bytes())
    assert data["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    pairs = list(zip(rows["E4"][68:102], rows["W4"][71:105], strict=True))
    results = []
    for item in [data["actual"], *data["controls"]]:
        seed = item.get("seed")
        rename = random.Random(seed).sample(range(83), 83) if seed is not None else list(range(83))
        mapped = [(rename[x], rename[y]) for x, y in pairs]
        base = next(r["prefix"] for r in item["cases"] if
                    r["axis"] == [0, 1, 2] and r["rounds"] == ROUNDS and r["separate"])
        result = dict(seed=seed, **experiment(mapped, base["key"]))
        results.append(result)
        print(seed, result["lower"], result["upper"], result["reserve_hits"], flush=True)
    output = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, Path(__file__), prior, HERE / "run.py", HERE / "SPARSE_PLAN.md", HERE / "sparse_bisection.json")},
                  coordinates="zero-based header-inclusive; first 22 aligned cells",
                  controls=results[1:], actual=results[0], plant=plant(pairs))
    (HERE / "sparse.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print("plant", output["plant"]["result"]["lower"], output["plant"]["result"]["upper"],
          output["plant"]["result"]["reserve_hits"])


if __name__ == "__main__":
    main()


