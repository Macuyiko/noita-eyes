import itertools
import json
import random
from pathlib import Path

from run import CHARTS, HERE, SOURCE, WINDOWS, determinant, digest, reduce


def grouped(data, trim, charts, stutter):
    phase_offset = {"E4": 0, "E5": 1, "W4": 1, "E1": stutter, "W1": stutter}
    result = []
    for a, i, b, j, length in WINDOWS[1:]:
        assert (i+phase_offset[a]) % 2 == (j+phase_offset[b]) % 2
        start = trim + ((i+trim+phase_offset[a]) % 2)
        trace = []
        for k in range(start, length-1, 2):
            block = []
            for phase, chart in enumerate(charts):
                x, y = data[a][i+k+phase], data[b][j+k+phase]
                for place in (25, 5, 1):
                    block.append((chart[x//place % 5] - chart[y//place % 5]) % 5)
            trace.append(block)
        result.append(trace)
    return result


def block_rank(traces):
    best = dict(rank=0)
    for width in range(1, max(map(len, traces))+1):
        columns = [(p, t) for p, row in enumerate(traces) for t in range(len(row)-width+1)]
        if min(6*width, len(columns)) <= best["rank"]:
            continue
        matrix = [[traces[p][t+i][k] for p, t in columns]
                  for i in range(width) for k in range(6)]
        pivots, rows = reduce(matrix, len(columns))
        if len(pivots) <= best["rank"]:
            continue
        ids = sorted(pivots)
        value = determinant([[matrix[i][j] for j in ids] for i in rows])
        assert value
        best = dict(rank=len(ids), width=width, rows=rows,
                    columns=[columns[i] for i in ids], determinant=value)
    return best


def measure(data):
    result = {}
    for trim in range(2):
        outcomes = [dict(charts=[a, b], stutter=s, **block_rank(grouped(data, trim, (a, b), s)))
                    for a, b, s in itertools.product(CHARTS, CHARTS, range(2))]
        result[trim] = outcomes
    return result


def plant():
    rng = random.Random(59620)
    taps = ([1, 2, 4, 0, 3], [2, 0, 2, 4, 2])
    trajectories = []
    for length in (16, 17, 8):
        z = [rng.randrange(5) for _ in range(5)]
        row = []
        for _ in range(length):
            block = []
            for phase in range(2):
                block.extend(z[phase:phase+3])
                z = z[1:] + [sum(a*b for a, b in zip(z, taps[phase])) % 5]
            row.append(block)
        trajectories.append(row)
    result = block_rank(trajectories)
    assert result["rank"] == 5
    return result


def main():
    source = HERE / "result.json"
    prior = json.loads(source.read_bytes())
    assert prior["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    actual = measure(rows)
    controls = []
    for prior_control in prior["controls"][:8]:
        seed = prior_control["seed"]
        chart = random.Random(seed).sample(range(83), 83)
        renamed = {p: [chart[x] for x in row] for p, row in rows.items()}
        controls.append(dict(seed=seed, measures=measure(renamed)))
    result = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, Path(__file__), HERE / "run.py",
                           HERE / "ALTERNATING_PLAN.md")},
                  coordinates="zero-based header-inclusive aligned pairs",
                  actual=actual, controls=controls, plant=plant())
    (HERE / "alternating.json").write_text(json.dumps(result, separators=(",", ":"))+"\n",
                                           encoding="utf-8")
    for trim in range(2):
        print(trim, sorted(set(x["rank"] for x in actual[trim])),
              [min(x["rank"] for x in r["measures"][trim]) for r in controls])


if __name__ == "__main__":
    main()
