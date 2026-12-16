import itertools
import json
import random
from pathlib import Path

from run import CHARTS, HERE, SOURCE, determinant, digest, reduce

COPIES = (("E2", 45), ("E2", 80), ("W1", 40), ("W1", 70))
SIX = COPIES + (("E1", 40), ("E1", 68))
REPEATS = (0, 1, 2, 4, 5, 7, 8, 10, 12, 17)
LONG = (
    ("E2", 39, "E2", 74, 32),
    ("E4", 57, "E5", 58, 33),
    ("E4", 68, "W4", 71, 34),
    ("E1", 33, "W1", 33, 17),
)


def partition(groups):
    classes = []
    for group in groups:
        new = set(group)
        hits = [a for a in classes if a & new]
        classes = [a for a in classes if not a & new]
        classes.append(new.union(*hits))
    return tuple(sorted(tuple(sorted(a)) for a in classes))


def offsets(gaps, kept):
    return [tuple((p, i+k+2*(j >= 2 and k >= gaps[j-2]))
                  for j, (p, i) in enumerate(COPIES)) for k in kept]


def policies():
    result = {}
    for trim in range(2):
        long = [[(a, i+k), (b, j+k)] for a, i, b, j, n in LONG for k in range(trim, n)]
        result[f"long_{trim}"] = partition(long)
        for gaps in itertools.product((11, 12), repeat=2):
            for name, kept in (("full", range(24)), ("repeat", REPEATS)):
                cab = offsets(gaps, kept)
                result[f"joint_{trim}_{name}_{gaps}"] = partition(long+cab)
                if trim == 0:
                    result[f"caboose_{name}_{gaps}"] = partition(cab)
        anchor = [[(p, i+k) for p, i in SIX] for k in range(trim, 9)]
        result[f"anchor_{trim}"] = partition(anchor)
    return result


def cert(matrix):
    pivots, rows = reduce(matrix, len(matrix[0]))
    columns = sorted(pivots)
    minor = [[matrix[i][j] for j in columns] for i in rows]
    d = determinant(minor)
    assert d
    return dict(rank=len(pivots), rows=rows, columns=columns, determinant=d)


def assess(observations):
    # Each frame gives three digit rows for the same ordered copies.
    constant = [1]*len(observations[0][0])
    joint = cert([constant] + [r for frame in observations for r in frame])
    ranks = [cert([constant] + frame) for frame in observations]
    weakest = min(range(len(ranks)), key=lambda i: ranks[i]["rank"])
    return dict(bound=3+joint["rank"]-ranks[weakest]["rank"], joint=joint,
                endpoint_ranks=[r["rank"] for r in ranks], weakest=weakest,
                weakest_rank=ranks[weakest])


def frame(data, chart, positions):
    return [[chart[data[p][i] // divisor % 5] for p, i in positions]
            for divisor in (25, 5, 1)]


def evaluate(data, chart, classes, trace=False):
    best = None
    for group in [classes] if trace else classes:
        if trace:
            times = group
        else:
            times = [[(p, i-1) for p, i in group], group]
        candidate = assess([frame(data, chart, time) for time in times])
        candidate["positions"] = times
        if best is None or candidate["bound"] > best["bound"]:
            best = candidate
    return best


def datasets(data, cases):
    outputs = {}
    traces = {
        "caboose_before_both_gaps": offsets((12, 12), range(11)),
        "caboose_after_both_gaps": offsets((12, 12), range(12, 24)),
        "six_copy_anchor": [[(p, start+k) for p, start in SIX] for k in range(9)],
    }
    for label, seq in [*cases.items(), *traces.items()]:
        records = [dict(chart=chart, **evaluate(data, chart, seq, label in traces))
                   for chart in CHARTS]
        outputs[label] = dict(lower_bound=min(r["bound"] for r in records), records=records)
    return outputs


def plant():
    rng = random.Random(59701)
    states = [[rng.randrange(5) for _ in range(4)] for _ in range(12)]
    observations = []
    for i in range(10):
        observations.append([[s[j] for s in states] for j in range(3)])
        # Successive affine permutations use different shear taps.
        x, y = i % 4, (i+1) % 4
        for state in states:
            state[x] = (state[x]+(i % 3+1)*state[y]+i) % 5
    result = assess(observations)
    assert result["bound"] == 4 and result["joint"]["rank"] == 5
    return result


def main():
    source = HERE / "result.json"
    prior = json.loads(source.read_bytes())
    assert prior["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = policies()
    actual = datasets(rows, cases)
    controls = []
    for item in prior["controls"][:8]:
        seed = item["seed"]
        labels = random.Random(seed).sample(range(83), 83)
        renamed = {p: [labels[x] for x in row] for p, row in rows.items()}
        measured = datasets(renamed, cases)
        controls.append(dict(seed=seed, bounds={k: x["lower_bound"] for k, x in measured.items()}))
    result = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, Path(__file__), HERE / "run.py",
                           HERE / "SELECTED_PLAN.md")},
                  coordinates="zero-based header-inclusive, destination positions",
                  actual=actual, controls=controls, plant=plant())
    (HERE / "selected.json").write_text(json.dumps(result, separators=(",", ":"))+"\n", encoding="utf-8")
    for name, measured in actual.items():
        print(name, measured["lower_bound"], [c["bounds"][name] for c in controls])


if __name__ == "__main__":
    main()
