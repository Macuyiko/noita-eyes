"""Certify some chart-independent latent disagreements in the Eyes."""

import hashlib
import json
import random
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.alternating_rank_atlas.run import atlas

CORPUS = ROOT/"data/corpus.json"
P = 83
INV = [0]+[pow(a, -1, P) for a in range(1, P)]
MODES = {"ratio": 2, "projective": 3}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def windows():
    early = [("W1", 34), ("W1", 64), ("E2", 39), ("E2", 74)]
    pairs = [(a, s, b, t, 23) for (a, s), (b, t) in combinations(early, 2)]
    pairs += [("E1", 34, b, t, 16) for b, t in early]
    late = [("E4", 68), ("W4", 71), ("E5", 69)]
    pairs += [(a, s, b, t, 30) for (a, s), (b, t) in combinations(late, 2)]
    return pairs + [("W4", 34, "E5", 33, 33), ("E4", 46, "E5", 47, 52)]


def history(row, n):
    frames = []
    visited = []
    for a in row:
        frames.append(tuple(visited) if len(visited) == n else None)
        visited = [a] + [x for x in visited if x != a][:n-1]
    return frames


def signatures(n):
    if n == 2:
        return [(83, 1), (0, 83)] + [(1, d) for d in range(2, 83) if 82%d == 0]
    return ([(84, 1), (1, 83)] + [(2, d) for d in range(2, 83) if 82%d == 0]
            + [(0, d) for d in range(2, 85) if 84%d == 0])


def obstruction(pairs, n):
    f, g = {}, {}
    for x, y in pairs:
        if f.setdefault(x, y) != y or g.setdefault(y, x) != x:
            return "bijection"
    fixed = sum(x == y for x, y in f.items())
    moving = {x for x, y in f.items() if x != y} | {y for x, y in f.items() if x != y}
    if not moving:
        return None
    seen = set()
    path_sizes, cycle_sizes = [], []
    for a in sorted(moving, key=lambda x: (x in g, x)):
        if a in seen:
            continue
        current, k = a, 0
        while current is not None and current not in seen:
            seen.add(current)
            k += 1
            current = f.get(current)
        (cycle_sizes if current is not None else path_sizes).append(k)
    total = P if n == 2 else P+1
    if all(fixed > f or f == total for f, _ in signatures(n)):
        return "fixed-points"
    for f, d in signatures(n):
        if (f >= fixed and len(moving) <= total-f
                and all(c == d for c in cycle_sizes)
                and all(s <= d for s in path_sizes)):
            return None
    return "cycle-or-path"


def code(q, frame, x):
    a, b = q[frame[0]], q[frame[1]]
    y = q[x]
    if len(frame) == 2:
        return (y-a)*INV[(a-b) % P] % P
    d = q[frame[2]]
    if y == d:
        return P
    return (y-a)*(b-d)*INV[(y-d)*(b-a) % P] % P


def analyze(a, b, charts, n):
    x, y = history(a, n), history(b, n)
    warm = next(j for j in range(len(a)) if x[j] and y[j])
    intervals = []
    for l in range(warm, len(a)):
        for stop in range(l+1, len(a)+1):
            pairs = list(zip(x[l], y[l], strict=True)) + list(zip(a[l:stop], b[l:stop], strict=True))
            why = obstruction(pairs, n)
            if why:
                intervals.append((l, stop, why))
                break
    certificate = []
    end = warm
    for l, stop, reason in sorted(intervals, key=lambda entry: (entry[1], entry[0])):
        if l >= end:
            certificate.append((l, stop, reason))
            end = stop
    different = [sum(code(q, x[t], a[t]) != code(q, y[t], b[t]) for t in range(warm, len(a)))
                 for q in charts]
    assert all(k >= len(certificate) for k in different)
    return dict(warm=warm, bound=len(certificate), certificate=certificate,
                atlas_min=min(different), mismatches=different)


def calibration():
    trials = []
    rng = random.Random(114800)
    for name, n in MODES.items():
        for i in range(4):
            q = rng.sample(range(P), P)
            inverse = {v: k for k, v in enumerate(q)}
            a = rng.sample([k for k in range(P) if q[k] != 0], 32)
            convert = (lambda v: (2*v+3) % P) if n == 2 else (lambda v: INV[v])
            b = [inverse[convert(q[k])] for k in a]
            fit = analyze(a, b, [q], n)
            assert fit["bound"] == fit["atlas_min"] == 0
            damaged = b.copy()
            damaged[12] = next(k for k in b if k not in b[9:16])
            bad = analyze(a, damaged, [q], n)
            assert 0 < bad["bound"] <= bad["atlas_min"]
            trials.append(dict(mode=name, chart=q, first=a, second=b, damaged=damaged,
                               positive=fit, negative=bad))
    return trials


def main():
    controls = calibration()
    data = json.loads(CORPUS.read_bytes())
    rows = data["full"]
    assert sum(len(rows[n]) for n in data["names"]) == 1036
    charts = atlas()[0]
    results = []
    for pa, s, pb, t, length in windows():
        a, b = rows[pa][s:s+length], rows[pb][t:t+length]
        fitted = {mode: analyze(a, b, charts, n) for mode, n in MODES.items()}
        results.append(dict(window=[pa,s,pb,t,length], modes=fitted))
        print(pa,s,pb,t,length,[(r["bound"],r["atlas_min"]) for r in fitted.values()])
    payload = dict(results=results, controls=controls, hashes={str(p.relative_to(ROOT)): sha(p) for p in
                    (CORPUS, Path(__file__), HERE/"PLAN.md", HERE.parent/"alternating_rank_atlas/run.py")})
    (HERE/"result.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
