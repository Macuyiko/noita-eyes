import json
from pathlib import Path

import numpy as np
from numba import njit

from bit_wheel import MOD, bits, equations
from decoder import inputs
from run import HERE, SOURCE, digest
from wheel_fit import FLIP, edges, fit, metrics, nullspace, plant

LINES = 12000


def pair_index(directions, active):
    pairs = np.asarray([(a, b) for phase in range(2)
                       for a in range(83*phase, 83*(phase+1))
                       for b in range(a+1, 83*(phase+1)) if active[a] and active[b]], dtype=np.int32)
    rows = []
    inverses = np.asarray([0] + [pow(i, -1, MOD) for i in range(1, MOD)], dtype=np.int32)
    for vector in directions:
        slopes = (vector[pairs[:, 0]] - vector[pairs[:, 1]]) % MOD
        mask = slopes != 0
        rows.append(np.column_stack((pairs[mask], inverses[slopes[mask]])))
    widths = np.asarray([len(r) for r in rows], dtype=np.int32)
    cache = np.zeros((len(rows), max(widths), 3), dtype=np.int32)
    for i, r in enumerate(rows):
        cache[i, :len(r)] = r
    return pairs, cache, widths


@njit
def optimize(directions, pairs, cache, widths, seed, start):
    np.random.seed(seed)
    key = start.copy()
    best = key.copy()
    best_score = 166 * 166
    histogram = np.zeros(83, np.int32)
    conflicts = np.zeros(len(pairs), np.int32)
    for i in range(12000):
        n = 0
        for j in range(len(pairs)):
            a, b = pairs[j]
            if key[a] == key[b]:
                conflicts[n] = j
                n += 1
        if n < best_score:
            best_score = n
            best = key.copy()
        if not n:
            return key, 0, i
        a, b = pairs[conflicts[np.random.randint(0, n)]]
        direction = -1
        count = 0
        for j in range(len(directions)):
            if directions[j, a] != directions[j, b]:
                count += 1
                if np.random.randint(0, count) == 0:
                    direction = j
        if direction < 0:
            return best, best_score, i
        histogram[:] = 0
        for j in range(widths[direction]):
            x, y, inv = cache[direction, j]
            t = ((key[y] - key[x]) * inv) % 83
            histogram[t] += 1
        delta = 0
        count = 0
        if np.random.random() < 0.06:
            delta = np.random.randint(1, 83)
        else:
            minimum = histogram[1:].min()
            for j in range(1, 83):
                if histogram[j] == minimum:
                    count += 1
                    if np.random.randint(0, count) == 0:
                        delta = j
            if minimum > histogram[0] and np.random.random() < 0.72:
                continue
        for j in range(166):
            key[j] = (key[j] + delta * directions[direction, j]) % 83
        if (i+1) % 1000 == 0:
            key = best.copy()
            for k in range(3):
                direction = np.random.randint(0, len(directions))
                delta = np.random.randint(1, 83)
                for j in range(166):
                    key[j] = (key[j] + delta * directions[direction, j]) % 83
    return best, best_score, 12000


def run(rows, ties, project):
    mat = equations(bits(rows, FLIP), ties, 2, False, True)
    for j in (FLIP, MOD+FLIP):
        mat.append([int(i == j) for i in range(2*MOD)])
    directions = nullspace(mat)
    active = np.any(np.asarray(mat) != 0, axis=0) if project else np.ones(166, dtype=bool)
    pairs, cache, widths = pair_index(directions, active)
    train, test = edges(rows)
    outcomes = []
    for seed in range(6):
        initial, _, _ = fit(directions, train, 590000 + seed, np.zeros(166, np.int32), False)
        key, count, moves = optimize(directions, pairs, cache, widths, 592000+seed, initial)
        entry = dict(seed=seed, collisions=int(count), lines=moves)
        if count == 0:
            for b in range(2):
                ids = range(83*b, 83*(b+1))
                remaining = sorted(set(range(83)) - {key[j] for j in ids if active[j]})
                for j, v in zip((i for i in ids if not active[i]), remaining, strict=True):
                    key[j] = v
            entry["collision_only"] = metrics(rows, ties, key, train, test)
            chosen, c, s = fit(directions, train, 593000+seed, key, True)
            assert c == 0
            entry["compacted"] = metrics(rows, ties, chosen, train, test)
        outcomes.append(entry)
    return dict(free=len(directions), active=[int(sum(active[:83])), int(sum(active[83:]))], outcomes=outcomes)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = inputs()["0_repeat_(11, 11)"]
    synthetic, known = plant(rows, ties)
    results = {"plant": run(synthetic, ties, True), "target": run(rows, ties, True)}
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "wheel_fit.py", HERE / "wheel_fit_initial.json",
                           HERE / "bit_wheel.py", HERE / "decoder.py", HERE / "WHEEL_FIT_PLAN.md")},
                   coordinates="zero-based header-inclusive; suffix raw floor(2n/3) onward",
                   cap=LINES, plant_key=known, results=results)
    (HERE / "wheel_projected.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    for name, r in results.items():
        print(name, r["active"], [(x["collisions"], x["lines"],
                      [(len(y["steps"]), y["suffix_hits"], y["suffix_size"])
                       for y in x.get("compacted", {}).get("phase", [])],
                      x.get("compacted", {}).get("pairing_compatible")) for x in r["outcomes"]])


if __name__ == "__main__":
    main()

