import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from realization import coeffs, digits, prior
from run import CHARTS, HERE, SOURCE, digest, reduce
from selected import partition, policies

KEYS = np.asarray([v for v in itertools.product(range(5), repeat=4)
                   if next((i for i in v if i), 1) == 1], dtype=np.int32)


def shapes(rows, chart):
    positions = [(p, i) for p, row in rows.items() for i in range(len(row))]
    index = {x: j for j, x in enumerate(positions)}
    visible = np.asarray([tuple(chart[d] for d in digits(rows[p][i]))
                          for p, i in positions], np.int32)
    return positions, index, visible


def encode(rows, index, visible, ties):
    result = []
    for group in ties:
        assert all(i >= 2 for p, i in group)
        before = np.asarray([index[prior(x)] for x in group], np.int32)
        after = np.asarray([index[x] for x in group], np.int32)
        for v in coeffs(len(group)):
            c = np.asarray(v, np.int32)
            a = not np.any(c @ visible[before] % 5)
            b = not np.any(c @ visible[after] % 5)
            if a or b:
                result.append((before, after, c, a, b))
    return result


def trajectory(rows, index, visible, a):
    matrix = np.zeros((len(index), 4), dtype=np.int32)
    for p, row in rows.items():
        for i in range(2, len(row)):
            b, c = index[p, i-1], index[p, i]
            matrix[c] = (a * matrix[b] + np.append(visible[b], 1)) % 5
    return matrix


def check_classes(rows, positions, index, visible, hidden, ties):
    states = [tuple(map(int, p)) + (int(h),) for p, h in zip(visible, hidden, strict=True)]
    decode = defaultdict(list)
    for p, i in positions:
        if i >= 2:
            x = (p, i)
            decode[states[index[prior(x)]], rows[p][i]].append(x)
    assert all(len({states[index[x]] for x in group}) == 1 for group in decode.values())

    def ranks(group):
        n = len(group)
        left = list(zip(*(states[index[prior(x)]] for x in group)))
        right = list(zip(*(states[index[x]] for x in group)))
        return [len(reduce([[1]*n] + block, n)[0]) for block in (left, right, left+right)]

    assert all(len(set(ranks(group))) == 1 for group in ties)
    merged = partition([*ties, *decode.values()])
    failures = sum(len(set(ranks(group))) != 1 for group in merged)
    return dict(occupied=len(set(states)), merged_classes=len(merged), failures=failures)


def evaluate(rows, chart, ties, known=None, audit=True):
    positions, index, visible = shapes(rows, chart)
    rules = encode(rows, index, visible, ties)
    outcome = []
    for a in range(5):
        support = trajectory(rows, index, visible, a)
        hidden = support @ KEYS.T % 5
        passed = np.ones(len(KEYS), dtype=bool)
        first_failure = Counter()
        for k, (before, after, c, l, r) in enumerate(rules):
            a0 = (c @ hidden[before] % 5 == 0) if l else False
            b0 = (c @ hidden[after] % 5 == 0) if r else False
            matches = a0 == b0
            hit = int(np.count_nonzero(passed & ~matches))
            if hit:
                first_failure[k] = hit
            passed &= matches
            if not np.any(passed):
                break
        survivors = []
        for i in np.flatnonzero(passed):
            weights = list(map(int, KEYS[i]))
            if (survivors or not audit) and known != (a, weights):
                survivors.append(dict(weights=weights))
                continue
            h = hidden[:, i]
            # Replay the actual scalar tracker on raw positions.
            for p, row in rows.items():
                z = 0
                for j in range(2, len(row)):
                    x = tuple(chart[d] for d in digits(row[j-1]))
                    z = (a*z + sum(int(c)*v for c, v in zip(KEYS[i], (*x, 1)))) % 5
                    assert z == h[index[p, j]]
            survivors.append(dict(weights=weights,
                                  **check_classes(rows, positions, index, visible, h, ties)))
        outcome.append(dict(a=a, survivors=survivors, first_failure=first_failure))
    return dict(dependencies=len(rules), outcomes=outcome)


def plant():
    rng = random.Random(59801)
    rows = {}
    hidden = {}
    a = 3
    weights = [0, 0, 1, 1]
    for p in ("a", "b", "c", "d"):
        x, y, z, h = 1, 0, 3, 0
        rows[p] = [28, 28]
        hidden[p] = [0, 0]
        for i in range(2, 50):
            move = rng.randrange(1, 5) if i < 10 else 1+(i % 4)
            x, y, z, h = (x+move) % 5, (y+h) % 5, (z+move*x) % 5, (a*h+z+1) % 5
            # Check invertibility on every state below.
            rows[p].append(25*x+5*y+z)
            hidden[p].append(h)
    for move in range(1, 5):
        out = {( (x+move)%5, (y+h)%5, (z+move*x)%5, (a*h+z+1)%5 )
               for x, y, z, h in itertools.product(range(5), repeat=4)}
        assert len(out) == 625
    ties = tuple(tuple((p, i) for p in rows) for i in range(10, 50))
    result = evaluate(rows, CHARTS[0], ties, known=(a, weights))
    known = next(x for x in result["outcomes"][a]["survivors"] if x["weights"] == weights)
    assert not known["failures"]
    return dict(a=a, weights=weights, result=result)


def main():
    positive = plant()
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036 and len(KEYS) == 157
    assert len({a[1] for a in rows.values()}) == 1
    unique = {}
    for name, tied in policies().items():
        if name.startswith(("long_", "joint_")):
            unique.setdefault(tied, []).append(name)
    reference = HERE / "result.json"
    prior_data = json.loads(reference.read_bytes())
    assert prior_data["hashes"]["corpus.json"] == digest(SOURCE)
    controls = []
    actual = []
    for source in [None, *(x["seed"] for x in prior_data["controls"][:8])]:
        labels = random.Random(source).sample(range(83), 83) if source is not None else list(range(83))
        data = {p: [labels[x] for x in row] for p, row in rows.items()}
        results = []
        for tied, names in unique.items():
            outcomes = [dict(chart=chart, **evaluate(data, chart, tied, audit=source is None)) for chart in CHARTS]
            n = sum(len(x["survivors"]) for r in outcomes for x in r["outcomes"])
            results.append(dict(cases=names, survivors=n, details=outcomes if source is None else None))
        if source is None:
            actual = results
        else:
            controls.append(dict(seed=source, results=results))
        print(source, [(x["cases"][0], x["survivors"]) for x in results], flush=True)
    result = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, reference, Path(__file__), HERE / "realization.py",
                           HERE / "selected.py", HERE / "TRACKER_PLAN.md")},
                  coordinates="zero-based header-inclusive, raw 1 reset",
                  actual=actual, controls=controls, positive=positive)
    (HERE / "tracker.json").write_text(json.dumps(result, separators=(",", ":"))+"\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    main()


