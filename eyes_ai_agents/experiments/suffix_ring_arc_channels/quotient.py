import hashlib
import itertools
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def reduce(matrix, width):
    pivots = {}
    for col in range(width):
        start = len(pivots)
        pivot = next((i for i in range(start,len(matrix)) if matrix[i][col]),None)
        if pivot is None:
            continue
        matrix[start],matrix[pivot] = matrix[pivot],matrix[start]
        scale = pow(matrix[start][col],-1,P)
        matrix[start] = [x*scale % P for x in matrix[start]]
        for i,line in enumerate(matrix):
            if i != start and line[col]:
                matrix[i] = [(a-line[col]*b)%P for a,b in zip(line,matrix[start],strict=True)]
        pivots[col] = start
    return pivots


def scan(rows, loc, key):
    pairs = [[rows[p][t-2:t+1] for p,t in e["cells"]] for e in loc]
    active = sorted({x for pair in pairs for word in pair for x in word})
    n = len(active)
    ids = {x:i for i,x in enumerate(active)}
    matrix = []
    if key:
        index = {x:j for j,x in enumerate(key)}

        def skip(word):
            a,b,c = map(index.__getitem__,word)
            return int(0 < (b-a)%P < (c-a)%P)

    for left,right in pairs:
        a,_,c = left
        x,_,z = right
        coeff = [0]*n
        for s, w in [(a,-1),(c,1),(x,1),(z,-1)]:
            coeff[ids[s]] += w
        matrix.append([v%P for v in coeff] + ([skip(left)-skip(right)] if key else []))
    original = [row[:] for row in matrix]
    pivots = reduce(matrix,n)
    free = [i for i in range(n) if i not in pivots]
    directions = {}
    for col in range(n):
        if col in pivots:
            directions[col] = tuple(-matrix[pivots[col]][f]%P for f in free)
        else:
            directions[col] = tuple(int(f==col) for f in free)
    classes = {}
    for col in range(n):
        classes.setdefault(directions[col],[]).append(active[col])
    groups = sorted(classes.values(),key=lambda group:(-len(group),group))
    for i,r in enumerate(free):
        vector = [directions[c][i] for c in range(n)]
        assert all(sum(a*b for a,b in zip(row[:n],vector,strict=True))%P==0 for row in original)
        assert vector[r] == 1
    result = dict(active=n, rank=len(pivots), nullity=len(free), groups=groups,
        completions_per_active_placement=math.factorial(P-n))
    if not key:
        assert list(map(len,groups)) == [68,2] and len(free) == 2
        result["active_placements_upper_bound_with_known_rhs"] = P-len(groups[0])
        return result
    assert all(line[-1]%P==0 for line in matrix[len(pivots):])
    anchor = free[0]
    shifts = P**(len(free)-1)
    assert shifts <= P**2
    constants = [matrix[pivots[c]][-1]%P if c in pivots else 0 for c in range(n)]
    distinct = physical = 0
    planted = [(index[x]-index[active[anchor]])%P for x in active]
    found = False
    inactive = sorted(set(range(P))-set(active))
    for values in itertools.product(range(P),repeat=len(free)-1):
        coords = [sum(a*b for a,b in zip(directions[c],(0,*values),strict=True))%P for c in range(n)]
        slots = [(a+b)%P for a,b in zip(constants,coords,strict=True)]
        if len(set(slots)) != n:
            continue
        distinct += 1
        for row in original:
            assert sum(a*b for a,b in zip(row[:n],slots,strict=True))%P == row[-1]%P
        assigned = dict(zip(slots,active,strict=True))
        unused = iter(inactive)
        ring = [assigned[j] if j in assigned else next(unused) for j in range(P)]
        found |= slots == planted
        by_label = dict(zip(active,slots,strict=True))

        def gate(word):
            a,b,c = map(by_label.__getitem__,word)
            return int(0 < (b-a)%P < (c-a)%P)

        if any(gate(left)-gate(right) != row[-1] for (left,right),row in zip(pairs,original,strict=True)):
            continue
        def jump(word):
            a,b,c = word
            reduced = [x for x in ring if x != b]
            return (reduced.index(c)-reduced.index(a))%(P-1)

        assert all(jump(left)==jump(right) for left,right in pairs)
        physical += 1
    assert found and physical > 0
    result.update(anchored_assignments=shifts, distinct=distinct, physical_same_rhs=physical,
                  planted_placement_enumerated=found)
    return result


def main():
    corpus = ROOT/"data/corpus.json"
    source = HERE.parent/"suffix_ring_jump/sources.json"
    policy = HERE.parent/"suffix_ring_all_inside/result.json"
    plants = read(source)
    loc = read(policy)["retained"]
    rows = [p["rows"] for p in plants] + [read(corpus)["full"]]
    keys = [p["ring"] for p in plants] + [None]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    results = [scan(r,loc,k) for r,k in zip(rows,keys,strict=True)]
    paths = [corpus,source,policy,Path(__file__).resolve(),HERE/"QUOTIENT_PLAN.md"]
    out = dict(cases=results,hashes={p.relative_to(ROOT).as_posix():
        hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        key_hashes=[hashlib.sha256(bytes(k)).hexdigest() for k in keys if k])
    (HERE/"quotient.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print([(r["rank"], [len(g) for g in r["groups"]], r.get("physical_same_rhs")) for r in results])


if __name__ == "__main__":
    main()
