import itertools
import json
import math
import random
from pathlib import Path

import numpy as np
from numba import njit

from bit_wheel import MOD, bits, equations
from decoder import inputs
from run import HERE, SOURCE, digest

FLIP = 30
CAP = 80000


def nullspace(matrix):
    pivots = {}
    for row in matrix:
        row = np.asarray(row, dtype=np.int32) % MOD
        for j in range(2 * MOD):
            v = int(row[j])
            if not v:
                continue
            if j not in pivots:
                pivots[j] = row * pow(v, -1, MOD) % MOD
                break
            row = (row - v * pivots[j]) % MOD
    free = [i for i in range(2 * MOD) if i not in pivots]
    out = np.zeros((len(free), 2*MOD), dtype=np.int32)
    for k, i in enumerate(free):
        out[k, i] = 1
    for i in sorted(pivots, reverse=True):
        out[:, i] = -(out @ pivots[i]) % MOD
    assert not np.any((np.asarray(matrix) @ out.T) % MOD)
    return out


def edges(rows):
    states = bits(rows, FLIP)
    train, test = [], []
    for p, row in rows.items():
        for i in range(1, len(row)):
            a, b = states[p, i - 1]
            x, y = states[p, i]
            (train if i < 2 * len(row) // 3 else test).append((a + MOD*b, x + MOD*y, b))
    return [np.asarray(x, dtype=np.int32) for x in (train, test)]


@njit
def evaluate(key, train, score_steps):
    counts = np.zeros(166, np.int32)
    collisions = 0
    for i in range(166):
        bucket = key[i] + (i // 83) * 83
        collisions += counts[bucket]
        counts[bucket] += 1
    used = 0
    if score_steps:
        present = np.zeros(166, np.uint8)
        for i in range(len(train)):
            x, y, bit = train[i]
            bucket = (key[y] - key[x]) % 83 + bit * 83
            if not present[bucket]:
                present[bucket] = 1
                used += 1
    return collisions, used


@njit
def fit(directions, train, seed, start, compact):
    np.random.seed(seed)
    if compact:
        key = start.copy()
    else:
        coefficients = np.random.randint(0, 83, len(directions))
        key = np.zeros(166, np.int32)
        for i in range(len(directions)):
            for j in range(166):
                key[j] = (key[j] + coefficients[i] * directions[i, j]) % 83
    best = key.copy()
    c, s = evaluate(key, train, compact)
    best_c, best_s = c, s
    score = (5 * c + s) if compact else c
    proposal = key.copy()
    for i in range(80000):
        if not compact and best_c == 0:
            break
        k = np.random.randint(0, len(directions))
        delta = np.random.randint(1, 83)
        for j in range(166):
            proposal[j] = (key[j] + delta*directions[k, j]) % 83
        c, s = evaluate(proposal, train, compact)
        new = (5 * c + s) if compact else c
        t = 1.65 * (1 - (i % 20000) / 20000) + 0.07
        if new <= score or np.random.random() < math.exp((score - new) / t):
            key, proposal = proposal, key
            score = new
            if c < best_c or (c == best_c and s < best_s):
                best = key.copy()
                best_c, best_s = c, s
        if (i+1) % 20000 == 0:
            key = best.copy()
            score = (5 * best_c + best_s) if compact else best_c
    return best, best_c, best_s


def metrics(rows, ties, key, train, test):
    assert all(sorted(key[i:i+83]) == list(range(83)) for i in (0, 83))
    assert key[FLIP] == key[MOD+FLIP] == 0
    states = bits(rows, FLIP)

    def step(x):
        p, i = x
        eye, b = states[p, i-1]
        next_eye, c = states[x]
        return b, int((key[next_eye + MOD*c] - key[eye + MOD*b]) % MOD)

    paired = set()
    for group in ties:
        same = [set(), set()]
        for x in group:
            b, d = step(x)
            same[b].add(d)
        assert max(map(len, same)) <= 1
        if all(same):
            paired.add((next(iter(same[0])), next(iter(same[1]))))
    phase = []
    wheels = [dict((int(key[b*MOD+x]), x) for x in range(MOD)) for b in range(2)]
    for p, row in rows.items():
        for i in range(1, len(row)):
            eye, b = states[p, i-1]
            phase0, d = step((p, i))
            assert b == phase0
            coord = (key[eye+MOD*b] + d) % MOD
            nxt_bit = b ^ int(coord == 0)
            assert (wheels[nxt_bit][coord], nxt_bit) == states[p, i]
    for b in range(2):
        known = {int((key[y]-key[x]) % MOD) for x, y, bit in train if bit == b}
        unseen = [int((key[y]-key[x]) % MOD) for x, y, bit in test if bit == b]
        phase.append(dict(steps=sorted(known), test_steps=len(set(unseen)),
                          suffix_hits=sum(x in known for x in unseen), suffix_size=len(unseen)))
    paired = sorted(paired)
    return dict(key=list(map(int, key)), phase=phase, tied_pairs=paired,
                pairing_compatible=len(paired) == len({x for x, _ in paired}) == len({y for _, y in paired}))


def plant(rows, ties):
    rng = random.Random(59071)
    maps = [[FLIP] + rng.sample([x for x in range(83) if x != FLIP], 82) for _ in range(2)]
    coord = [w.index(x) for w in maps for x in range(83)]
    moves = [rng.sample(range(1, 83), 8) for _ in range(2)]
    code = {x:k for g in ties for k in [rng.randrange(8)] for x in g}
    out = {}
    # Seed both actual and plant at the common raw-1 eye. Choose a valid
    # starting eye for raw 0 by running the first plant step backward.
    for p, row in rows.items():
        b, x = 0, coord[66]
        first = code.get((p, 1), rng.randrange(8))
        out[p] = [maps[0][(x - moves[0][first]) % MOD], 66]
        for i in range(2, len(row)):
            d = moves[b][code.get((p, i), rng.randrange(8))]
            x = (x + d) % MOD
            b ^= int(x == 0)
            out[p].append(maps[b][x])
    train, test = edges(out)
    known = metrics(out, ties, np.asarray(coord), train, test)
    assert known["pairing_compatible"]
    assert all(len(r["steps"]) == 8 and r["suffix_hits"] == r["suffix_size"] for r in known["phase"])
    return out, known


def run(rows, ties):
    states = bits(rows, FLIP)
    mat = equations(states, ties, 2, False, True)
    for j in (FLIP, MOD+FLIP):
        mat.append([int(i == j) for i in range(2*MOD)])
    directions = nullspace(mat)
    train, test = edges(rows)
    outcomes = []
    for seed in range(6):
        initial, collision, _ = fit(directions, train, 590000 + seed, np.zeros(166, np.int32), False)
        entry = dict(seed=seed, collisions=int(collision))
        if collision == 0:
            entry["collision_only"] = metrics(rows, ties, initial, train, test)
            key, remaining, support = fit(directions, train, 591000+seed, initial, True)
            assert remaining == 0
            entry["compacted"] = metrics(rows, ties, key, train, test)
            assert support == sum(len(b["steps"]) for b in entry["compacted"]["phase"])
        outcomes.append(entry)
    return dict(free=len(directions), outcomes=outcomes)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = inputs()["0_repeat_(11, 11)"]
    assert all(t == ties for name, t in inputs().items() if name.startswith("0_repeat_"))
    synthetic, known = plant(rows, ties)
    results = {"plant": run(synthetic, ties), "target": run(rows, ties)}
    receipt = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, Path(__file__), HERE / "bit_wheel.py", HERE / "decoder.py",
                   HERE / "WHEEL_FIT_PLAN.md")},
                   coordinates="zero-based header-inclusive; suffix raw floor(2n/3) onward",
                   cap=CAP, plant_key=known, results=results)
    (HERE / "wheel_fit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    for name, r in results.items():
        print(name, r["free"], [(x["collisions"], [(len(y["steps"]), y["suffix_hits"], y["suffix_size"])
                              for y in x.get("compacted", {}).get("phase", [])],
                              x.get("compacted", {}).get("pairing_compatible")) for x in r["outcomes"]])


if __name__ == "__main__":
    main()

