from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "data/corpus.json"
RELATIONS = ROOT / "experiments/marker_policy_dependence/result.json"
ROWS = json.loads(SOURCE.read_bytes())["full"]
WINDOWS = json.loads(RELATIONS.read_bytes())["maximal"]


def update(target, source, scale):
    for key, value in source.items():
        target[key] += scale * value
        if target[key] == 0:
            del target[key]


def term(cell, ring):
    name, t = cell
    a, b, c = ROWS[name][t-2:t+1]
    older = (a-b-1) % 83 if ring else a-(a>b)
    return {(0,c): 1, (1,b): 1, (2,b,c): -1, (3,): older}


def dependencies(ties, ring):
    pivots = {}
    for i, (left, right) in enumerate(ties):
        row = Counter(term(left, ring))
        update(row, term(right, ring), -1)
        used = Counter({i: 1})
        while row and min(row)[0] < 2:
            key = min(row)
            if key not in pivots:
                pivots[key] = row, used
                break
            prior, support = pivots[key]
            scale = -Fraction(row[key], prior[key])
            update(row, prior, scale)
            update(used, support, scale)
        else:
            multiplier = lcm(*(x.denominator for x in map(Fraction, used.values())))
            yield ({k:int(v*multiplier) for k,v in row.items()},
                   {k:int(v*multiplier) for k,v in used.items()})


def impossible(row):
    rhs = row.get((3,), 0)
    # Every deletion bit ranges independently over zero and one.
    residues = {0}
    for key, coefficient in row.items():
        if key != (3,):
            residues |= {(x + coefficient) % 82 for x in residues}
            if len(residues) == 82:
                return False
    return rhs % 82 not in residues


def search(ties, ring):
    basis = [(row, support) for row, support in dependencies(ties, ring) if row]
    tried = 0
    for width in range(1, min(4, len(basis))+1):
        for subset in combinations(basis, width):
            for tail in product((1,-1), repeat=width-1):
                tried += 1
                signs = (1, *tail)
                row = Counter()
                for sign, (part, _) in zip(signs, subset):
                    update(row, part, sign)
                if impossible(row):
                    support = Counter()
                    for sign, (_, used) in zip(signs, subset):
                        update(support, used, sign)
                    return {"basis":len(basis), "tried":tried,
                            "terms":[[coefficient,*ties[i]] for i,coefficient in sorted(support.items())]}
    return {"basis":len(basis), "tried":tried, "terms":None}


def main():
    assert sum(map(len, ROWS.values())) == 1036
    assert impossible({(2,0,1):2, (3,):1})
    assert not impossible({(2,0,1):2, (3,):2})
    results = {}
    for gap, trim, ring in product((11,12),(0,1),(0,1)):
        ties = [((a,p+d),(b,q+d)) for i,(a,p,b,q,n) in enumerate(WINDOWS)
                if not trim or i not in (1,2) for d in range(trim,n)]
        for d in range(trim,24):
            w = d+2*(d>=gap)
            ties.extend((("E2",45+d),cell) for cell in
                        (("E2",80+d),("W1",40+w),("W1",70+w)))
        result = search(ties, ring)
        results[f"{gap}_{trim}_{ring}"] = result
        print(gap, trim, ring, result["basis"], result["tried"], bool(result["terms"]))
    paths = [SOURCE,RELATIONS,HERE/"PLAN.md",Path(__file__)]
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")


if __name__ == "__main__":
    main()
