import hashlib
import itertools
import json
import random
from pathlib import Path

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "data/corpus.json"
AXES = list(itertools.permutations(range(3)))
CAP = 5000


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digits(x):
    return x // 25, x // 5 % 5, x % 5


def chart(x, axis):
    value = digits(x)
    return tuple(value[i] for i in axis)


def power(state, count, key, separate=False):
    a, b, c = state
    for i in range(count):
        a, b, c = b, c, (a + key[(25*i if separate else 0)+5*b+c]) % 5
    return a, b, c


def options(a, b, rounds, separate):
    result = []
    for middle in itertools.product(range(5), repeat=rounds-3):
        tape = a + middle + b
        key = {}
        for i in range(rounds):
            x, y, z, w = tape[i:i+4]
            j, move = (25*i if separate else 0)+5*y+z, (w-x) % 5
            if key.setdefault(j, move) != move:
                break
        else:
            result.append(tuple(sorted(key.items())))
    return sorted(set(result))


def fit(edges, rounds, separate=False):
    rows = [options(a, b, rounds, separate) for a, b in edges]
    visits = 0
    capped = False

    def search(pending, key):
        nonlocal visits, capped
        if visits >= CAP:
            capped = True
            return None
        visits += 1
        if not pending:
            return key
        choice = None
        for k, candidates in enumerate(pending):
            valid = [p for p in candidates if all(key.get(i, v) == v for i, v in p)]
            if not valid:
                return None
            if choice is None or len(valid) < len(choice[1]):
                choice = k, valid
        k, candidates = choice
        rest = pending[:k] + pending[k+1:]
        for candidate in candidates:
            result = search(rest, key | dict(candidate))
            if result is not None or capped:
                return result
        return None

    fit = search(rows, {})
    output = dict(status="unknown" if capped else "infeasible" if fit is None else "fits",
                  visits=visits)
    if fit is not None:
        key = [fit.get(i, 0) for i in range(25*(rounds if separate else 1))]
        assert all(power(a, rounds, key, separate) == b for a, b in edges)
        output.update(key=key, determined=sorted(fit))
    return output


def sat(edges, rounds, separate=False):
    # Encode the forward recurrence directly with a separate one-hot tape
    # per edge. A local clause forbids every wrong function output.
    table = [[1+5*i+k for k in range(5)] for i in range(25*(rounds if separate else 1))]
    formula = []
    next_var = 1 + 5*len(table)

    def exactly_one(variables):
        formula.append(variables)
        formula.extend([-x, -y] for x, y in itertools.combinations(variables, 2))

    for row in table:
        exactly_one(row)
    for a, b in edges:
        tape = []
        for k in range(rounds+3):
            row = list(range(next_var, next_var+5))
            next_var += 5
            exactly_one(row)
            tape.append(row)
            if k < 3:
                formula.append([row[a[k]]])
            if k >= rounds:
                formula.append([row[b[k-rounds]]])
        for k in range(rounds):
            values = []
            for j in range(k, k+4):
                values.append((a[j],) if j < 3 else (b[j-rounds],) if j >= rounds else range(5))
            for x, y, z, w in itertools.product(*values):
                formula.append([-tape[k][x], -tape[k+1][y], -tape[k+2][z],
                                -tape[k+3][w], table[(25*k if separate else 0)+5*y+z][(w-x) % 5]])
    with Minisat22(bootstrap_with=formula) as solver:
        solver.conf_budget(50000)
        return solver.solve_limited()


def experiment(pairs, audit=False):
    train = set(pairs[:22])
    test = sorted(set(pairs[22:]) - train)
    result = []
    for axis, rounds, separate in itertools.product(AXES, (3, 4, 5), (False, True)):
        a = [(chart(x, axis), chart(y, axis)) for x, y in sorted(train)]
        b = [(chart(x, axis), chart(y, axis)) for x, y in test]
        first, full = fit(a, rounds, separate), fit(a+b, rounds, separate)
        if audit:
            for status, edges in ((first["status"], a), (full["status"], a+b)):
                second = sat(edges, rounds, separate)
                assert status == "unknown" or (second is not None and second == (status == "fits"))
        if "key" in first:
            first["reserve_hits"] = sum(power(x, rounds, first["key"], separate) == y for x, y in b)
        result.append(dict(axis=axis, rounds=rounds, separate=separate, prefix=first, full=full))
    return dict(reserve_pairs=len(test), cases=result)


def plants():
    rng = random.Random(59401)
    output = {}
    for r, separate in itertools.product((3, 4, 5), (False, True)):
        key = [rng.randrange(5) for _ in range(25*(r if separate else 1))]
        source = rng.sample(list(itertools.product(range(5), repeat=3)), 28)
        edges = [(a, power(a, r, key, separate)) for a in source]
        assert len({b for _, b in edges}) == len(edges)
        result = fit(edges, r, separate)
        assert result["status"] == "fits" and sat(edges, r, separate)
        output[str((r, separate))] = dict(key=key, result=result)
    return output


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    pairs = list(zip(rows["E4"][68:102], rows["W4"][71:105], strict=True))
    assert len(pairs) == 34 and len(set(pairs)) == 27
    actual = experiment(pairs, audit=True)
    controls = []
    for seed in range(594100, 594116):
        labels = random.Random(seed).sample(range(83), 83)
        controls.append(dict(seed=seed, **experiment([(labels[x], labels[y]) for x, y in pairs])))
    receipt = dict(hashes={p.name: digest(p) for p in (SOURCE, Path(__file__), HERE / "PLAN.md")},
                  coordinates="zero-based header-inclusive half-open",
                  windows=[["E4", 68, 102], ["W4", 71, 105]], controls=controls,
                  actual=actual, plants=plants())
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("reserve", actual["reserve_pairs"])
    for item in [actual, *controls]:
        print(item.get("seed", "target"),
              [(c["rounds"], c["axis"], c["separate"], c["prefix"]["status"], c["full"]["status"],
                c["prefix"].get("reserve_hits")) for c in item["cases"]
               if any(c[key]["status"] != "infeasible" for key in ("prefix", "full"))])


if __name__ == "__main__":
    main()

