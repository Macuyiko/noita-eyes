import itertools
import json
from pathlib import Path

import numpy as np

from bit_wheel import MOD, bits, solve
from decoder import inputs
from run import HERE, SOURCE, digest

SIZE = 2*MOD


def forms(rows, ties, flip):
    states = bits(rows, flip)
    classes = []
    for group in ties:
        phases = [[], []]
        for p, i in group:
            x, b = states[p, i-1]
            y, c = states[p, i]
            phases[b].append((x+b*MOD, y+c*MOD))
        classes.append(phases)
    return classes


def matrices(classes, flip, slopes):
    pairs = []
    equations = []
    for halves in classes:
        representatives = []
        for b, edges in enumerate(halves):
            if not edges:
                continue
            changes = []
            for x, y in edges:
                row = np.zeros(SIZE, np.int32)
                row[x] -= slopes[b]
                row[y] += 1
                changes.append(row)
            equations.extend(c-changes[0] for c in changes[1:])
            representatives.append(changes[0])
        if len(representatives) == 2:
            pairs.append(representatives)
    for b in range(2):
        row = np.zeros(SIZE, np.int32)
        row[flip+b*MOD] = 1
        equations.append(row)
    return equations, np.asarray(pairs)


def base(matrix):
    pivots = {}
    for x in matrix:
        v = x % MOD
        for i in np.flatnonzero(v):
            # Re-evaluate entries after each subtraction.
            break
        else:
            continue
        for i in range(int(i), SIZE):
            k = int(v[i])
            if not k:
                continue
            if i not in pivots:
                pivots[i] = v * pow(k, -1, MOD) % MOD
                break
            v = (v - k*pivots[i]) % MOD
    free = sorted(set(range(SIZE))-pivots.keys())
    result = np.zeros((SIZE, len(free)), np.int32)
    result[free, np.arange(len(free))] = 1
    for i in sorted(pivots, reverse=True):
        result[i] = -(pivots[i] @ result) % MOD
    assert not np.any((np.asarray(matrix) @ result) % MOD)
    return result


def collision(signature):
    for b in range(2):
        if len({v.tobytes() for v in signature[b*MOD:(b+1)*MOD]}) < MOD:
            return True
    return False


def run(classes, flip, slopes):
    matrix, pairs = matrices(classes, flip, slopes)
    changes = []
    while True:
        signature = base(matrix)
        if collision(signature):
            proof = solve([r.tolist() for r in matrix], 2)
            assert "collision" in proof
            return dict(derived=changes, **proof)
        steps = (pairs @ signature) % MOD
        new = []
        for b in range(2):
            eq = {}
            for i, step in enumerate(steps):
                k = step[b].tobytes()
                a = eq.setdefault(k, i)
                if np.array_equal(step[1-b], steps[a, 1-b]):
                    continue
                new.append(pairs[a, 1-b]-pairs[i, 1-b])
                changes.append((a, i, 1-b))
        if not new:
            return dict(rank=SIZE-signature.shape[1], derived=changes)
        matrix.extend(new)


def check_plant(slopes):
    flip = 30
    wheel = [[flip] + [(a * i) % MOD for i in range(MOD)
                       if (a*i) % MOD != flip] for a in (11, 23)]
    key = [w.index(x) for w in wheel for x in range(MOD)]
    rows = {}
    for p, start in (("a", 0), ("b", 21), ("c", 32)):
        bit = 0
        x = start
        rows[p] = [x, x]
        for i in range(70):
            c = (slopes[bit]*key[x+bit*MOD] + ((i % 8)+1)*(bit+1)) % MOD
            bit ^= c == 0
            x = wheel[bit][c]
            rows[p].append(x)
    ties = tuple(tuple((p, i) for p in rows) for i in range(2, 72))
    classes = forms(rows, ties, flip)
    matrix, _ = matrices(classes, flip, slopes)
    assert not np.any((np.asarray(matrix) @ np.asarray(key)) % MOD)
    result = run(classes, flip, slopes)
    assert "collision" not in result
    return result["rank"]


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    controls = {str(s): check_plant(s) for s in ((1, 1), (3, 3), (1, 82), (82, 1))}
    cases = inputs()
    results = []
    for name in ("windows_0", "0_repeat_(11, 11)", "0_full_(11, 11)"):
        survivors = []
        for flip in (11, 30, 63, 82):
            classes = forms(rows, cases[name], flip)
            for slopes in [*((m, m) for m in range(1, MOD)), (1, 82), (82, 1)]:
                r = dict(policy=name, flip=flip, slopes=slopes, **run(classes, flip, slopes))
                results.append(r)
                if "collision" not in r:
                    survivors.append((flip, slopes, r["rank"]))
        print(name, len(survivors), survivors[:20], flush=True)
    assert len(results) == 1008
    record = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "decoder.py", HERE / "bit_wheel.py",
                           HERE / "DRIFT_PLAN.md")},
                  coordinates="zero-based header-inclusive destination",
                  controls=controls, results=results)
    (HERE / "drift_scalar.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
