"""Exact read-head agreement under an arbitrary shared lower shuffle."""
import hashlib
import json
import random
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data/corpus.json"
A = set(range(58, 90))
B = set(range(69, 98))


def digest(obj):
    return hashlib.sha256(json.dumps(obj).encode()).hexdigest()


def physical(rows, top, rotation, encrypt=False):
    streams = {}
    for name, row in rows.items():
        hold = top
        lower = [v for v in range(83) if v != top]
        result = []
        for x in row:
            h = x if encrypt else lower.index(x)
            result.append(lower[h] if encrypt else h)
            hold, lower[h] = lower[h], hold
            new = lower.copy()
            for i, dest in enumerate(rotation):
                new[dest] = lower[i]
            lower = new
        streams[name] = result
    return streams


def token_stream(row, top):
    pos = {c: i for i, c in enumerate(v for v in range(83) if v != top)}
    stream = []
    for c in row:
        slot = pos.pop(c)
        stream.append(slot)
        pos[top] = slot
        top = c
    return stream


def optimal(weights):
    _, perm = linear_sum_assignment(weights, maximize=True)
    # Construct and check an upper bound independent of the solver verdict.
    assigned = weights[np.arange(82), perm]
    price = np.zeros(82, dtype=int)
    for _ in range(83):
        needed = (weights - assigned[:, None] + price[perm, None]).max(axis=0)
        if np.all(needed <= price):
            break
        price = np.maximum(price, needed)
    left = assigned - price[perm]
    assert (left[:, None] + price >= weights).all()
    assert left.sum() + price.sum() == assigned.sum()
    tight = left[:, None] + price == weights
    graph = tight[np.argsort(perm)]
    _, component = connected_components(graph, directed=True, connection='strong')
    possible = tight & (component[perm, None] == component)
    forced = possible & (possible.sum(axis=1)[:, None] == 1)
    return perm.tolist(), possible, forced


def solve(rows, skip):
    result = {}
    for label, subset in [('A', A), ('B', B), ('union', A | B)]:
        best = -1
        scores = {}
        for top in range(83):
            if any(row[0] == top for row in rows.values()):
                continue
            p, q = [token_stream(rows[n], top) for n in ('E4', 'E5')]
            w = np.zeros((82, 82), dtype=int)
            for i in subset:
                w[q[i+1-skip], p[i-skip]] += 1
            perm, possible, forced = optimal(w)
            score = int(w[np.arange(82), perm].sum())
            scores[top] = score
            if score > best:
                best = score
                winner = top, perm
                ever_equal, ever_unequal = set(), set()
            if score == best:
                for i in subset:
                    pair = q[i+1-skip], p[i-skip]
                    if possible[pair]:
                        ever_equal.add(i)
                    if not forced[pair]:
                        ever_unequal.add(i)
        top, perm = winner
        heads = physical(rows, top, perm)
        assert physical(heads, top, perm, True) == rows
        missed = sorted(i for i in subset if heads['E4'][i-skip] != heads['E5'][i+1-skip])
        assert len(subset) - len(missed) == best
        result[label] = dict(best=best, length=len(subset), missed=missed,
                             always_missed=sorted(subset-ever_equal),
                             can_miss=sorted(ever_unequal),
                             top=top, rotation=perm, scores=scores,
                             key_sha256=digest(winner))
        if label == 'union':
            feasible = []
            for omit in combinations(sorted(ever_unequal), len(subset)-best):
                for t, optimum in scores.items():
                    if optimum != best:
                        continue
                    x, y = [token_stream(rows[n], t) for n in ('E4','E5')]
                    required = {(y[i+1-skip], x[i-skip]) for i in subset.difference(omit)}
                    if len(required) == len(dict(required)) == len({b for a,b in required}):
                        feasible.append(omit)
                        break
            result[label]['optimal_omissions'] = feasible
    return result


def main():
    data = json.loads(CORPUS.read_bytes())
    rng = random.Random(1351001)
    report = dict(corpus_sha256=hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
                  code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  coordinates='zero-based raw, entry removed from each window; E5 offset +1',
                  frames=[])
    for skip in [0, 1]:
        rows = {n: data['full'][n][skip:] for n in data['names']}
        ranks = {n: [rng.randrange(37) for _ in r] for n, r in rows.items()}
        for i in A | B:
            ranks['E5'][i+1-skip] = ranks['E4'][i-skip]
        key = rng.randrange(83), rng.sample(range(82), 82)
        plant = physical(ranks, *key, True)
        assert physical(plant, *key) == ranks
        calibration = solve(plant, skip)
        assert all(r['best'] == r['length'] for r in calibration.values())
        target = solve(rows, skip)
        print(skip, {k: (r['best'], r['length']) for k, r in target.items()})
        report['frames'].append(dict(skip=skip, target=target, plant=calibration,
                                     plant_key_sha256=digest(key)))
    (HERE / 'result.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
