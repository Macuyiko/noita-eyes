import itertools
import json
import random
from pathlib import Path

import numpy as np

from bit_wheel import MOD, bits, solve
from decoder import inputs
from run import HERE, SOURCE, digest

SIZE = 4 * MOD


def nullspace(matrix):
    base = {}
    for row in matrix:
        values = np.asarray(row, dtype=np.int32) % MOD
        for j in range(SIZE):
            q = int(values[j])
            if not q:
                continue
            if j not in base:
                base[j] = values * pow(q, -1, MOD) % MOD
                break
            values = (values - q * base[j]) % MOD
    free = sorted(set(range(SIZE)) - base.keys())
    signature = np.zeros((SIZE, len(free)), np.int32)
    signature[free, np.arange(len(free))] = 1
    for j in sorted(base, reverse=True):
        signature[j] = -(base[j] @ signature) % MOD
    assert not np.any((np.asarray(matrix) @ signature) % MOD)
    return signature


def model(rows, ties, flip, independent, known=None):
    states = bits(rows, flip)
    initial = []
    mixed = []

    def difference(p, i):
        a, b = states[p, i-1]
        c, d = states[p, i]
        form = np.zeros(SIZE, np.int32)
        form[a + b*MOD] = -1
        form[c + (2+d)*MOD] = 1
        return form

    for group in ties:
        phases = [[x for x in group if states[x[0], x[1]-1][1] == b] for b in range(2)]
        if all(phases):
            mixed.append([difference(*half[0]) for half in phases])
        for half in phases if independent else [group]:
            initial.extend(difference(*a) - difference(*b) for a, b in zip(half, half[1:]))
    for b in range(2):
        row = np.zeros(SIZE, np.int32)
        row[(2+b)*MOD+flip] = 1
        initial.append(row)

    rows = initial[:]
    additions = []
    if independent:
        pair = np.asarray(mixed)
        while len(mixed):
            sig = (pair @ nullspace(rows)) % MOD
            new = []
            for a, b in itertools.combinations(range(len(mixed)), 2):
                same = np.all(sig[a] == sig[b], axis=1)
                if same[0] == same[1]:
                    continue
                phase = int(same[0])
                new.append(pair[a, phase] - pair[b, phase])
                additions.append((a, b, phase))
            if not new:
                break
            rows.extend(new)
    if known is not None:
        assert not np.any((np.asarray(rows) @ np.asarray(known)) % MOD)
    result = solve([r.tolist() for r in rows], 4)
    if "collision" in result:
        assert known is None
        x, y = result["collision"]
        assert x != y and x // MOD == y // MOD
        witness = np.zeros(SIZE, dtype=np.int32)
        for j, value in result["combination"]:
            witness = (witness + value*rows[j]) % MOD
        assert {j: int(v) for j, v in enumerate(witness) if v} == {x: 1, y: 82}
    return dict(initial_rows=len(initial), mixed=len(mixed), derived=additions, **result)


def plant(independent):
    rng = random.Random(59200 + independent)
    flip = 30
    order = [rng.sample(range(MOD), MOD) for _ in range(2)]
    order += [[flip] + rng.sample([x for x in range(MOD) if x != flip], MOD-1)
              for _ in range(2)]
    maps = [[w.index(x) for x in range(MOD)] for w in order]
    steps = [rng.sample(range(1, MOD), 8)]
    steps.append(rng.sample(range(1, MOD), 8) if independent else steps[0])
    for p in range(8):
        next_states = set()
        for bit, x in itertools.product(range(2), range(MOD)):
            coordinate = (maps[bit][x] + steps[bit][p]) % MOD
            b = bit ^ (coordinate == 0)
            next_states.add((b, order[2+b][coordinate]))
        assert len(next_states) == 166
    word = [rng.randrange(8) for _ in range(70)]
    rows = {}
    for name, start in (("a", 5), ("b", 7), ("c", 15)):
        bit = 0
        x = start
        rows[name] = [x, x]
        for p in word:
            coordinate = (maps[bit][x] + steps[bit][p]) % MOD
            bit ^= coordinate == 0
            x = order[2+bit][coordinate]
            rows[name].append(x)
    ties = tuple(tuple((name, i) for name in rows) for i in range(2, len(word)+2))
    key = sum(maps, [])
    result = model(rows, ties, flip, independent, key)
    assert "collision" not in result
    return dict(key=key, steps=steps, result=result)


def main():
    r = HERE / "sparse_bit.json"
    parity = json.loads(r.read_bytes())
    assert parity["hashes"]["corpus.json"] == digest(SOURCE)
    flips = {t: sorted(map(int, next(x for x in parity["results"]
                                   if x["cases"] == [f"windows_{t}"])["single_eye_decoders"]))
             for t in range(2)}
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = {}
    for name, ties in inputs().items():
        cases.setdefault(ties, []).append(name)
    negative = np.zeros(SIZE, np.int32)
    negative[3], negative[8] = 1, -1
    assert solve([negative.tolist()], 4)["collision"] == (3, 8)
    controls = {str(ind): plant(ind) for ind in (False, True)}
    results = []
    for tied, names in cases.items():
        trim = 0 if "0" in names[0].split("_")[:2] else 1
        for flip, ind in itertools.product(flips[trim], (False, True)):
            result = model(rows, tied, flip, ind)
            results.append(dict(cases=names, flip=flip, independent=ind, **result))
        print(names[0], {i: [z["flip"] for z in results if z["cases"] == names
                             and z["independent"] == i and "collision" not in z]
                         for i in (False, True)})
    receipt = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, r, Path(__file__), HERE / "bit_wheel.py", HERE / "decoder.py",
                   HERE / "DRIFT_PLAN.md")},
                   coordinates="zero-based header-inclusive destination",
                   controls=controls, results=results)
    (HERE / "drift.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
