import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "data/corpus.json"
WINDOWS = [
    ("E2", 39, "E2", 74, 32),
    ("E4", 57, "E5", 58, 33),
    ("E4", 68, "W4", 71, 34),
    ("E1", 33, "W1", 33, 17),
]
CHARTS = [(0, 1, *p) for p in itertools.permutations((2, 3, 4))]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows_for(data, trim, chart):
    def vec(x):
        return [chart[x//25], chart[x//5 % 5], chart[x % 5]]
    traces = []
    for a, i, b, j, n in WINDOWS:
        traces.append([[(x-y) % 5 for x, y in zip(vec(u), vec(v))]
                       for u, v in zip(data[a][i+trim:i+n], data[b][j+trim:j+n], strict=True)])
    return traces


def reduce(matrix, n):
    pivots = {}
    retained = []
    for i, source in enumerate(matrix):
        row = [x % 5 for x in source]
        for j in range(n):
            q = row[j]
            if not q:
                continue
            if j in pivots:
                row = [(x-q*y) % 5 for x, y in zip(row, pivots[j])]
            else:
                pivots[j] = [(x*pow(q, -1, 5)) % 5 for x in row]
                retained.append(i)
                break
        else:
            if len(row) > n and row[n]:
                return None, None
    return pivots, retained


def determinant(rows):
    # Literal elimination on the square certificate, with column order
    # fixed in advance and no use of the rank producer's pivots.
    m = [list(row) for row in rows]
    value = 1
    for i in range(len(m)):
        j = next((j for j in range(i, len(m)) if m[j][i] % 5), None)
        if j is None:
            return 0
        if j != i:
            m[i], m[j] = m[j], m[i]
            value = -value
        p = m[i][i] % 5
        value = (value*p) % 5
        for j in range(i+1, len(m)):
            q = m[j][i]*pow(p, -1, 5) % 5
            for k in range(i, len(m)):
                m[j][k] = (m[j][k] - q*m[i][k]) % 5
    return value % 5


def rank(traces):
    best = dict(rank=0, lag=0)
    for lag in range(1, max(map(len, traces))+1):
        columns = [(i, t) for i, trace in enumerate(traces)
                   for t in range(len(trace)-lag+1)]
        if min(3*lag, len(columns)) <= best["rank"]:
            continue
        matrix = [[traces[i][t+j][k] for i, t in columns]
                  for j in range(lag) for k in range(3)]
        pivots, chosen = reduce(matrix, len(columns))
        if len(pivots) > best["rank"]:
            indices = sorted(pivots)
            minor = [[matrix[r][c] for c in indices] for r in chosen]
            residue = determinant(minor)
            assert residue
            best = dict(rank=len(indices), lag=lag, rows=chosen,
                        columns=[columns[i] for i in indices], determinant=residue)
    return best


def train(traces):
    train = [x[:2*len(x)//3] for x in traces]
    for order in range(1, 19):
        # Avoid scoring orders with no time-series constraints at all.
        matrix = [[t[i+j][k] for j in range(order+1)]
                  for t in train for i in range(len(t)-order) for k in range(3)]
        basis, _ = reduce(matrix, order)
        if basis is None or len(basis) != order:
            continue
        taps = [0]*order
        for j in range(order-1, -1, -1):
            taps[j] = (basis[j][-1] - sum(basis[j][k]*taps[k]
                                         for k in range(j+1, order))) % 5
        if not taps[0]:
            continue
        hits = []
        for complete, prefix in zip(traces, train, strict=True):
            if len(prefix) < order:
                hits.append(None)
                continue
            prediction = list(prefix)
            for t in range(len(prefix), len(complete)):
                prediction.append([sum(c*prediction[t-order+j][k] for j, c in enumerate(taps)) % 5
                                   for k in range(3)])
            hits.append([sum(a == b for a, b in zip(prediction[len(prefix):],
                                                  complete[len(prefix):], strict=True)),
                         len(complete)-len(prefix)])
        return dict(order=order, taps=taps, suffix_hits=hits)
    return None


def measure(data):
    result = {}
    for trim in (0, 1):
        results = []
        for chart in CHARTS:
            traces = rows_for(data, trim, chart)
            results.append(dict(chart=chart, joint=rank(traces),
                                separate=[rank([t]) for t in traces], forecast=train(traces)))
        candidates = [r for r in results if r["forecast"] is not None]
        winner = min(candidates, key=lambda r: (r["forecast"]["order"], r["chart"])) if candidates else None
        result[trim] = dict(results=results, selected=winner)
    return result


def control():
    rng = random.Random(59605)
    taps = [2, 1, 4, 0, 3]
    traces = []
    for n in (32, 33, 34, 17):
        tape = [rng.randrange(5) for _ in taps]
        for _ in range(n):
            tape.append(sum(x*y for x, y in zip(taps, tape[-5:])) % 5)
        traces.append([tape[i:i+3] for i in range(n)])
    estimate = train(traces)
    assert estimate["taps"] == taps
    assert all(x == y for x, y in estimate["suffix_hits"])
    assert rank(traces)["rank"] == len(taps)
    return dict(taps=taps, forecast=estimate, rank=rank(traces))


def main():
    data = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, data.values())) == 1036
    result = measure(data)
    controls = []
    for seed in range(596100, 596132):
        chart = random.Random(seed).sample(range(83), 83)
        shuffled = {p: [chart[x] for x in row] for p, row in data.items()}
        controls.append(dict(seed=seed, result=measure(shuffled)))
    receipt = dict(hashes={p.name: digest(p) for p in (SOURCE, Path(__file__), HERE / "PLAN.md")},
                  coordinates="zero-based header-inclusive starts plus lengths",
                  windows=WINDOWS, actual=result, controls=controls, plant=control())
    (HERE / "result.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    for trim, found in result.items():
        print(trim, [(r["joint"]["rank"], [s["rank"] for s in r["separate"]],
                      r["forecast"]) for r in found["results"]], flush=True)
        print("controls joint minima", [min(r["joint"]["rank"]
              for r in c["result"][trim]["results"]) for c in controls],
              "forecast", sum(c["result"][trim]["selected"] is not None for c in controls))


if __name__ == "__main__":
    main()
