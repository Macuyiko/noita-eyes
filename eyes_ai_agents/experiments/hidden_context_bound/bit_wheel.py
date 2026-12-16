import itertools
import json
import random
from pathlib import Path

from decoder import inputs
from run import HERE, SOURCE, digest

MOD = 83


def bits(rows, flip):
    states = {}
    for p, row in rows.items():
        b = int(row[1] == flip)
        for i, eye in enumerate(row):
            if i:
                b ^= int(eye == flip)
            states[p, i] = (eye, b)
    return states


def equations(states, ties, banks, reverse, independent=False):
    n = MOD * banks

    def step(x):
        p, i = x
        start, sb = states[p, i-1]
        end, eb = states[x]
        sign = -1 if reverse and sb else 1
        return (start + MOD*(sb if banks == 2 else 0),
                end + MOD*(eb if banks == 2 else 0), sign)

    rows = []
    partitions = []
    for group in ties:
        if independent:
            for phase in (0, 1):
                partitions.append(tuple(x for x in group if states[x[0], x[1]-1][1] == phase))
        else:
            partitions.append(group)
    for group in partitions:
        for a, b in zip(group, group[1:]):
            x, y, s = step(a)
            u, v, t = step(b)
            row = [0] * n
            for i, d in ((x, -s), (y, s), (u, t), (v, -t)):
                row[i] += d
            rows.append(row)
    return rows


def solve(rows, banks):
    n = MOD * banks
    basis = {}
    for k, row in enumerate(rows):
        v = [x % MOD for x in row]
        witness = [0] * len(rows)
        witness[k] = 1
        for i in range(n):
            value = v[i]
            if not value:
                continue
            if i not in basis:
                factor = pow(value, -1, MOD)
                basis[i] = ([(x * factor) % MOD for x in v],
                            [(x * factor) % MOD for x in witness])
                break
            a, b = basis[i]
            v = [(x - value*y) % MOD for x, y in zip(v, a)]
            witness = [(x - value*y) % MOD for x, y in zip(witness, b)]
    # Two coordinates are forced equal precisely when they have the same
    # coefficients in the nullspace parametrized by the free coordinates.
    free = sorted(set(range(n)) - basis.keys())
    values = {i: [int(i == j) for j in free] for i in free}
    for i in sorted(basis, reverse=True):
        row, _ = basis[i]
        values[i] = [(-sum(row[j] * values[j][k] for j in range(i+1, n) if row[j])) % MOD
                     for k in range(len(free))]
    for bank in range(banks):
        names = {}
        for i in range(bank*MOD, (bank+1)*MOD):
            key = tuple(values[i])
            if key in names:
                x, y = names[key], i
                v = [int(j == x) - int(j == y) for j in range(n)]
                c = [0] * len(rows)
                for j in range(n):
                    value = v[j]
                    if value:
                        row, witness = basis[j]
                        v = [(a - value*b) % MOD for a, b in zip(v, row)]
                        c = [(a + value*b) % MOD for a, b in zip(c, witness)]
                assert not any(v)
                assert all(sum(t*row[j] for t, row in zip(c, rows)) % MOD ==
                           (int(j == x) - int(j == y)) % MOD for j in range(n))
                return dict(rank=len(basis), collision=(x, y),
                            combination=[(j, v) for j, v in enumerate(c) if v])
            names[key] = i
    return dict(rank=len(basis))


def plant(banks, reverse, independent=False):
    rng = random.Random(589 + 2*banks + reverse)
    # Fix the switch at coordinate zero in both banks. The source bit and
    # next coordinate then determine the next eye, including on a switch.
    wheels = [[0] + rng.sample(range(1, MOD), MOD-1) for _ in range(banks)]
    index = [[wheel.index(x) for x in range(MOD)] for wheel in wheels]
    states = {}
    word = [3, 5, 11, 19, 1, 2, 4, 8] * 9
    for p, start in enumerate((0, 4, 11)):
        b, x = p % 2, start
        states[p, 0] = (wheels[b if banks == 2 else 0][x], b)
        for i, step in enumerate(word, 1):
            increment = (7 * step + 1) % MOD if independent and b else step
            x = (x + (-increment if reverse and b else increment)) % MOD
            b ^= int(x == 0)
            states[p, i] = (wheels[b if banks == 2 else 0][x], b)
    tied = tuple(tuple((p, i) for p in range(3)) for i in range(1, len(word)+1))
    rows = equations(states, tied, banks, reverse, independent)
    key = sum(index, [])
    assert all(sum(x*y for x, y in zip(row, key)) % MOD == 0 for row in rows)
    result = solve(rows, banks)
    assert "collision" not in result
    return dict(rank=result["rank"], key=key)


def main():
    prior = HERE / "sparse_bit.json"
    old = json.loads(prior.read_bytes())
    assert old["hashes"]["corpus.json"] == digest(SOURCE)
    flips = sorted(map(int, old["results"][0]["single_eye_decoders"]))
    assert flips == [11, 30, 63, 82]
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    assert "collision" in solve([[1, -1] + [0]*(MOD-2)], 1)
    control = {f"{b}_{r}": plant(b, r) for b, r in itertools.product((1, 2), (False, True))}
    control["independent"] = plant(2, False, True)
    cases = inputs()
    unique = {}
    for name, tied in cases.items():
        unique.setdefault(tied, []).append(name)
    result = []
    for tied, names in unique.items():
        for flip, banks, reverse in itertools.product(flips, (1, 2), (False, True)):
            mat = equations(bits(rows, flip), tied, banks, reverse)
            result.append(dict(cases=names, flip=flip, banks=banks, reverse=reverse,
                               **solve(mat, banks)))
        for flip in flips:
            mat = equations(bits(rows, flip), tied, 2, False, True)
            result.append(dict(cases=names, flip=flip, banks=2, reverse=False,
                               independent=True, **solve(mat, 2)))
    total_checks = []
    for r in result:
        if "collision" in r or not r.get("independent"):
            continue
        flip = r["flip"]
        mat = equations(bits(rows, flip), cases[r["cases"][0]], 2, False, True)
        marker = [int(i == flip) - int(i == MOD + flip) for i in range(2*MOD)]
        total_checks.append(dict(cases=r["cases"], flip=flip, **solve(mat + [marker], 2)))
    summary = {}
    for trim in range(2):
        selected = [r for r in result if r["cases"][0].startswith((str(trim), f"windows_{trim}"))]
        for banks, rev in itertools.product((1, 2), (False, True)):
            block = [r for r in selected if r["banks"] == banks and r["reverse"] == rev and not r.get("independent")]
            summary[f"{trim}_{banks}_{rev}"] = [sum("collision" in r for r in block), len(block)]
        block = [r for r in selected if r.get("independent")]
        summary[f"{trim}_independent"] = [sum("collision" in r for r in block), len(block)]
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, prior, HERE / "decoder.py", HERE / "run.py", Path(__file__),
                           HERE / "BIT_WHEEL_PLAN.md")},
                  coordinates="zero-based header-inclusive destination",
                  summary=summary, controls=control, results=result, total_checks=total_checks)
    (HERE / "bit_wheel.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(summary)
    print([(r["cases"][0], r["flip"], r.get("collision")) for r in total_checks])


if __name__ == "__main__":
    main()



