"""Independent modular rank verification of degree and prediction certificates."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def tri(x):
    a,r = divmod(x,25)
    b,c = divmod(r,5)
    return a,b,c


def ranks(edges, degree):
    powers = [(i,j,k) for i,j,k in product(range(5),repeat=3) if i+j+k<=degree]
    lhs = [[a**i*b**j*c**k%5 for a,b,c in (tri(x) for x,y in edges)]
           for i,j,k in powers]
    rhs = [list(col) for col in zip(*(tri(y) for x,y in edges))]
    # Reduce feature columns, then append the three output columns.
    remaining = list(range(len(edges)))
    pivots = []
    def insert(column):
        for row, base in pivots:
            q = column[row]
            if q:
                column = [(a-q*b)%5 for a,b in zip(column,base)]
        row = next((r for r in remaining if column[r]),None)
        if row is not None:
            inv = (0,1,3,2,4)[column[row]]
            pivots.append((row,[(v*inv)%5 for v in column]))
            remaining.remove(row)
    for col in lhs:
        insert(col)
    rank = len(pivots)
    for col in rhs:
        insert(col)
    return rank,len(pivots)


def consistent(edges,d):
    a,b = ranks(edges,d)
    return a==b


def prediction(edges,d,a,answer):
    rank,_ = ranks(edges,d)
    if answer is None:
        return ranks(edges+[(a,0)],d)[0] == rank+1
    return (ranks(edges+[(a,answer)],d) == (rank,rank) and
            not consistent(edges+[(a,(answer+1)%125)],d))


def main():
    data = json.loads((HERE/"result.json").read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in data["hashes"].items())
    maps = {n:list(map(tuple,edges)) for n,edges in data["maps"].items()}
    original = json.loads((ROOT/"experiments/projective_eye_maps/result.json").read_bytes())["results"]
    for group in ("registered","caboose11","caboose12"):
        for i,edges in enumerate(original[group]["maps"]):
            name = f"reg{i}" if group=="registered" else f"gap{group[-2:]}_{i}"
            assert maps[name] == list(map(tuple,edges))
    f,g = dict(maps["reg1"]),dict(maps["reg2"])
    assert set(maps["relative"]) == {(x,y) for x,a in f.items() for y,b in g.items() if a==b}
    for n,fit in data["actual"].items():
        edges = maps[n]
        minimum = fit["minimum"]
        assert consistent(edges,minimum) and not consistent(edges,minimum-1)
        for d,result in fit["forecast"].items():
            d=int(d)
            if result.get("inconsistent"):
                assert not consistent(edges[:-4],d)
            else:
                assert consistent(edges[:-4],d)
                assert all(prediction(edges[:-4],d,x,p) for x,y,p in result["tests"])
        used = dict(edges)
        forced = {int(x):y for x,y in fit["completion"]["forced"].items()}
        for a in range(83):
            if a not in used:
                assert prediction(edges,minimum,a,forced.get(a))
    fixed = [(a,b) for a,b in maps["relative"] if a==b]
    for d,row in data["relative"].items():
        d=int(d)
        assert ranks(fixed,d) == (row["rank"],row["rank"])
        assert all(prediction(fixed,d,a,p) for a,b,p in row["moving"])
    for control in data["controls"]:
        labels = control["labels"]
        assert sorted(labels)==list(range(83))
        for n,edges in maps.items():
            changed=[(labels[x],labels[y]) for x,y in edges]
            d=control["maps"][n]["minimum"]
            assert consistent(changed,d) and not consistent(changed,d-1)
    print("PASS independent column ranks, degree bounds, and target forecasts/completions.")


if __name__=="__main__":
    main()
