from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import lcm
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
rows = json.loads((root / "data/corpus.json").read_bytes())["full"]
windows = json.loads((root / "experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]


def term(cell, ring):
    panel, t = cell
    a, b, c = rows[panel][t-2:t+1]
    labels = list(range(83))
    labels = labels[b+1:] + labels[:b] if ring else [x for x in labels if x != b]
    return {(0,c): 1, (1,b): 1, (2,b,c): -1, (3,): labels.index(a)}


def add_scaled(target, source, scale):
    for key, value in source.items():
        target[key] += value * scale
        if not target[key]:
            del target[key]


def find_certificate(ties, ring):
    basis = {}
    for i, (a, b) in enumerate(ties):
        row = Counter(term(a, ring))
        add_scaled(row, term(b, ring), -1)
        combination = Counter({i: 1})
        while row and min(row)[0] < 2:
            key = min(row)
            if key not in basis:
                basis[key] = row, combination
                break
            old, sources = basis[key]
            scale = -Fraction(row[key], old[key])
            add_scaled(row, old, scale)
            add_scaled(combination, sources, scale)
        else:
            multiple = lcm(*(Fraction(x).denominator for x in combination.values()))
            coefficients = {i: int(c * multiple) for i,c in combination.items()}
            literal = Counter()
            for j,c in coefficients.items():
                left, right = ties[j]
                add_scaled(literal, term(left, ring), c)
                add_scaled(literal, term(right, ring), -c)
            assert all(k[0] >= 2 for k in literal)
            rhs = literal.pop((3,), 0)
            lo = sum(c for c in literal.values() if c < 0)
            hi = sum(c for c in literal.values() if c > 0)
            if lo + ((rhs-lo) % 82) > hi:
                return {"terms": [[c, *ties[j]] for j,c in coefficients.items()],
                        "rhs": rhs, "low": lo, "high": hi}


certificates = {}
for gap, trim, ring in product((11, 12), (0, 1), (False, True)):
    ties = [((a,p+d),(b,q+d)) for i,(a,p,b,q,n) in enumerate(windows)
            if not trim or i not in (1,2) for d in range(trim,n)]
    for d in range(trim,24):
        w = d + 2 * (d >= gap)
        ties.extend([(("E2",45+d), cell) for cell in
                     (("E2",80+d),("W1",40+w),("W1",70+w))])
    result = find_certificate(ties, ring)
    certificates[f"{gap}_{trim}_{int(ring)}"] = result
    print(gap,trim,ring, None if result is None else
          (len(result["terms"]), result["rhs"], result["low"], result["high"]))
(here / "certificates.json").write_text(json.dumps(certificates, indent=2) + "\n")
