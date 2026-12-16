"""Rebuild interval bounds with dynamic programming and replay substitutions."""

import hashlib
import json
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_charts():
    digits = [[i//25, i//5%5, i%5] for i in range(P)]
    raw = [list(range(P))]
    raw += [[pow((i-t) % P, P-2, P) for i in range(P)] for t in range(P)]
    for axes in permutations(range(3)):
        for order in permutations(range(5)):
            keys = [tuple(order[row[k]] for k in axes) for row in digits]
            arranged = {key: i for i, key in enumerate(sorted(keys))}
            raw.append([arranged[key] for key in keys])
    return list(dict.fromkeys(tuple((v-q[0])*pow((q[1]-q[0]) % P, P-2, P) % P for v in q)
                              for q in raw))


def frame(row, t, dimension):
    return list(dict.fromkeys(row[:t][::-1]))[:dimension]


def permitted(pairs, n):
    arrows = dict(pairs)
    distinct = set(pairs)
    if len(arrows) != len(distinct) or len(set(arrows.values())) != len(distinct):
        return False
    if all(a == b for a, b in distinct):
        return True
    fixed = sum(a == b for a, b in distinct)
    moved = set.union(*({a, b} for a, b in distinct if a != b))
    components = []
    for edge in moved:
        nxt = edge
        path = []
        while nxt in moved and nxt not in path:
            path.append(nxt)
            nxt = arrows.get(nxt)
        components.append((len(path), nxt in path))
    for actualfixed in range(fixed, n):
        if n == 2:
            lengths = [83] if actualfixed == 0 else [d for d in range(2, 83) if 82 % d == 0]
        else:
            lengths = [[d for d in range(2, 85) if 84 % d == 0],
                       [83], [d for d in range(2, 83) if 82 % d == 0]][actualfixed]
        if len(moved) > 81+n-actualfixed:
            continue
        for d in lengths:
            if all(k == d if cyclic else k <= d for k, cyclic in components):
                return True
    return False


def literal(q, row, i, n):
    previous = [q[v] for v in frame(row, i, n)]
    a, b = previous[:2]
    x = q[row[i]]
    d = previous[2] if n == 3 else None
    numerator = x-a
    denominator = a-b
    if n == 3:
        numerator *= d-b
        denominator *= x-d
    return numerator*pow(denominator % P, P-2, P) % P if denominator % P else 83


def replay(q, a, b, n, start):
    assert sorted(q) == list(range(P))
    return [i for i in range(start, len(a)) if literal(q, a, i, n) != literal(q, b, i, n)]


def check(a, b, n, rec, charts):
    start = next(i for i in range(len(a)) if len(frame(a, i, n)) == len(frame(b, i, n)) == n)
    assert rec["warm"] == start
    domain = range(start, len(a))
    frames = {l: list(zip(frame(a, l, n), frame(b, l, n), strict=True)) for l in domain}

    def impossible(l, r):
        return not permitted(frames[l]+list(zip(a[l:r], b[l:r], strict=True)), n)

    best = [0]*(len(a)+1)
    checks = 0
    for end in range(start+1, len(a)+1):
        best[end] = best[end-1]
        for l in range(start, end):
            if impossible(l, end):
                best[end] = max(best[end], best[l]+1)
            checks += 1
    assert best[-1] == rec["bound"] == len(rec["certificate"])
    last = start
    for l, r, _ in rec["certificate"]:
        assert last <= l < r <= len(a) and impossible(l, r)
        last = r
    counts = [len(replay(q, a, b, n, start)) for q in charts]
    assert rec["mismatches"] == counts and min(counts) == rec["atlas_min"]
    return checks


def main():
    raw = (HERE/"result.json").read_bytes()
    examples = (HERE/"stutter.json").read_bytes()
    result, stutter = json.loads(raw), json.loads(examples)
    for path, digest in result["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == digest
    for path, digest in stutter["hashes"].items():
        assert sha(((ROOT/"data" if path == "corpus.json" else HERE)/path).read_bytes()) == digest
    rows = json.loads((ROOT/"data/corpus.json").read_bytes())["full"]
    charts = check_charts()
    assert len(charts) == 443 and len(result["results"]) == 15
    checked = counts = 0
    for row in result["results"]:
        a, i, b, j, n = row["window"]
        left, right = rows[a][i:i+n], rows[b][j:j+n]
        for method, dim in (("ratio", 2), ("projective", 3)):
            checked += check(left, right, dim, row["modes"][method], charts)
            counts += len(charts)
    for control in result["controls"]:
        dim = 2 if control["mode"] == "ratio" else 3
        for text, field in (("second", "positive"), ("damaged", "negative")):
            checked += check(control["first"], control[text], dim, control[field], [control["chart"]])
            counts += 1
    a, b = rows["E1"][34:50], rows["W1"][34:50]
    for dim, case in stutter["cases"].items():
        dim = int(dim)
        checked += check(a, b, dim, case["proof"], [case["chart"]])
        different = replay(case["chart"], a, b, dim, case["proof"]["warm"])
        assert [t+34 for t in different] == case["disagreement"] == [36+dim]
        # The forced cell is a moved symbol in its frame between n distinct
        # fixed correspondences. Prove that its single-cell interval fails.
        t = 2+dim
        local = list(zip(frame(a, t, dim)+[a[t]], frame(b, t, dim)+[b[t]], strict=True))
        assert sum(x == y for x, y in local) == dim and not permitted(local, dim)
        counts += 1
    receipt = dict(status="PASS", result_sha256=sha(raw), stutter_sha256=sha(examples),
                   code_sha256=sha(Path(__file__).read_bytes()), tested_intervals=checked,
                   chart_comparisons=counts)
    (HERE/"audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(receipt)


if __name__ == "__main__":
    main()
