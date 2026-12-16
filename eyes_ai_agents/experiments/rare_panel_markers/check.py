import hashlib
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def count_words(n, a, b, boundary):
    """Inclusion-exclusion on glued consecutive occurrences of each label."""
    remaining = n-a-b
    if remaining < 0:
        return 0
    total = 0
    for x in range(max(1,a)):
        for y in range(max(1,b)):
            pa, pb = a-x, b-y
            choices = math.comb(max(a-1,0),x) * math.comb(max(b-1,0),y)
            all_orders = math.comb(pa+pb+remaining,pa) * math.comb(pb+remaining,pb)
            if boundary == 0 and pa:
                all_orders -= math.comb(pa+pb+remaining-1,pa-1) * math.comb(pb+remaining,pb)
            if boundary == 27 and pb:
                all_orders -= math.comb(pa+pb+remaining-1,pa) * math.comb(pb+remaining-1,pb-1)
            total += (-1)**(x+y) * choices * all_orders
    return total


def configurations(prefixes, lengths, a, b):
    ways = {(0,0): (1,1)}
    for prefix, n in zip(prefixes, lengths, strict=True):
        next_ways = {}
        for u,v in itertools.product(range(a+1),range(b+1)):
            denom = numer = 0
            for x,y in itertools.product(range(u+1),range(v+1)):
                count = count_words(n,x,y,prefix[-1] if prefix else None)
                prior_num, prior_den = ways.get((u-x,v-y),(0,0))
                denom += prior_den * count
                if x + prefix.count(0) <= 1 and y + prefix.count(27) <= 1:
                    numer += prior_num * count
            next_ways[u,v] = (numer,denom)
        ways = next_ways
    return ways[a,b]


def main():
    result = json.loads((HERE/"result.json").read_bytes())
    for name, digest in result["hashes"].items():
        assert sha(ROOT/name) == digest
    raw = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = [raw["full"][name] for name in raw["names"]]
    assert sum(map(len, rows)) == 1036
    openings = [0]*len(rows)
    for i,row in enumerate(rows):
        for j,other in enumerate(rows):
            if i == j:
                continue
            for end in range(2,min(len(row),len(other))+1):
                if row[1:end] != other[1:end]:
                    break
                openings[i] = max(openings[i],end-1)
    assert openings == result["shared_body_openings"]
    joint = []
    for view in result["views"]:
        start = view["start_raw"]
        all_counts = [[row[start:].count(c) for c in range(83)] for row in rows]
        unique = [c for c in range(83) if max(counts[c] for counts in all_counts) <= 1]
        assert unique == view["at_most_once_labels"]
        fixed = [row[start:1+n] for row,n in zip(rows,openings,strict=True)]
        tails = [len(row)-1-n for row,n in zip(rows,openings,strict=True)]
        a,b = [sum(counts[c] for counts in all_counts)-sum(p.count(c) for p in fixed) for c in [0,27]]
        num, den = configurations(fixed,tails,a,b)
        assert (num,den) == (view["joint"]["favorable"],view["joint"]["total"])
        assert view["joint"]["exact"] == str(Fraction(num,den))
        for code in [0,27]:
            positions = [[name,t,len(row)-1-t] for name,row in zip(raw["names"],rows,strict=True)
                         for t,c in enumerate(row) if c == code and t >= start]
            assert positions == view["positions"][str(code)] and all(p[2] > 0 for p in positions)
        joint.append(dict(view=start, probability=Fraction(num,den).__float__(), exact=str(Fraction(num,den))))
    audit = dict(status="PASS", independent_method="inclusion-exclusion on adjacent ordered occurrences",
                 joint=joint, result_sha256=sha(HERE/"result.json"), checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__ == "__main__":
    main()
