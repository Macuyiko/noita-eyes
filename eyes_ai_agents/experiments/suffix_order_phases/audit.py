from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"fixed.json").read_bytes())
for name, digest in saved["hashes"].items():
    assert sha256((root/name).read_bytes()).hexdigest() == digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
windows = json.loads((root/"experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
for case, result in saved["results"].items():
    gap, trim, ring, descending = map(int,case.split("_"))
    pairs = set()
    for i,(a,p,b,q,n) in enumerate(windows):
        if trim and i in (1,2):
            continue
        for k in range(trim,n):
            pairs.add(frozenset(((a,p+k),(b,q+k))))
    for k in range(trim,24):
        w = k + 2*(k >= gap)
        for cell in (("E2",80+k),("W1",40+w),("W1",70+w)):
            pairs.add(frozenset((("E2",45+k),cell)))

    def decode(cell):
        name,t = cell
        a,b,c = rows[name][t-2:t+1]
        output_order = [x for x in range(83) if x != b]
        older_order = output_order if not ring else [x%83 for x in range(b+1,b+83)]
        if descending:
            output_order = output_order[::-1]
        return b,output_order.index(c)-older_order.index(a)

    balance = [0]*83
    total = 0
    for first,second in result["cycle"]:
        assert frozenset((tuple(first),tuple(second))) in pairs
        b,left = decode(first)
        e,right = decode(second)
        balance[b] += 1
        balance[e] -= 1
        total += left-right
    assert not any(balance)
    assert total%82 == result["residue"] != 0
print("PASS: 16 literal phase-cycle certificates")

# Independent check that trimmed equations impose no relaxed flag condition.
from collections import Counter

def rank(matrix, modulus):
    pivots = {}
    for row in matrix:
        row = [x % modulus for x in row]
        for i, x in enumerate(row):
            if not x:
                continue
            if i not in pivots:
                inverse = pow(x, -1, modulus)
                pivots[i] = [(v * inverse) % modulus for v in row[i:]]
                break
            row[i:] = [(a - x*b) % modulus for a,b in zip(row[i:], pivots[i])]
    return len(pivots)


for gap in (11, 12):
    pairs = [((a,p+k),(b,q+k)) for i,(a,p,b,q,n) in enumerate(windows)
             if i not in (1,2) for k in range(1,n)]
    for k in range(1,24):
        w = k + 2*(k >= gap)
        pairs.extend((("E2",45+k),cell) for cell in
                     (("E2",80+k),("W1",40+w),("W1",70+w)))
    for ring in (False, True):
        equations = []
        columns = set()
        for pair in pairs:
            equation = Counter()
            for sign,(name,t) in zip((1,-1),pair):
                a,b,c = rows[name][t-2:t+1]
                equation[0,c] += sign
                equation[1,b] += sign
                equation[2,b,c] -= sign
                equation[3,] += sign * ((a-b-1)%83 if ring else a-(a>b))
            columns.update(equation)
            equations.append(equation)
        cols = sorted(columns)
        base = [key for key in cols if key[0] < 2]
        for modulus in (2, 41):
            assert rank([[row[k] for k in base] for row in equations],modulus) == rank(
                [[row[k] for k in cols] for row in equations],modulus)
print("PASS: rank comparisons verify all four trimmed projections")
