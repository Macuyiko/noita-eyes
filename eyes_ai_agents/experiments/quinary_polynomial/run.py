"""Exact polynomial interpolation and forced output checks over F5."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPONENTS = sorted(product(range(5),repeat=3),key=lambda x:(sum(x),x))
LIMIT = [sum(sum(e)<=degree for e in EXPONENTS) for degree in range(13)]


def digits(x):
    return x//25, x//5%5, x%5


def number(p):
    return 25*p[0]+5*p[1]+p[2]


FEATURES = [[pow(a,i,5)*pow(b,j,5)*pow(c,k,5)%5 for i,j,k in EXPONENTS]
            for a,b,c in map(digits,range(125))]


class Fit:
    def __init__(self, edges, degree):
        self.n = LIMIT[degree]
        self.basis = {}
        self.valid = True
        for a,b in edges:
            row = FEATURES[a][:self.n]+list(digits(b))
            self.reduce(row)
            pivot = next((i for i,x in enumerate(row[:self.n]) if x),None)
            if pivot is None:
                self.valid &= not any(row[self.n:])
            else:
                scale = pow(row[pivot],-1,5)
                self.basis[pivot] = [x*scale%5 for x in row]

    def reduce(self,row):
        for pivot in sorted(self.basis):
            scale = row[pivot]
            if scale:
                row[pivot:] = [(x-scale*y)%5 for x,y in
                               zip(row[pivot:],self.basis[pivot][pivot:],strict=True)]

    def predict(self,a):
        assert self.valid
        row = FEATURES[a][:self.n]+[0,0,0]
        self.reduce(row)
        if not any(row[:self.n]):
            return number([(-x)%5 for x in row[self.n:]])


def evaluate(edges, detailed=False):
    minimum = next(d for d in range(13) if Fit(edges,d).valid)
    results = {}
    used = {a for a,b in edges}
    for d in range(1,5):
        fit = Fit(edges[:-4],d)
        if fit.valid:
            tests = [[a,b,fit.predict(a)] for a,b in edges[-4:]]
            exact = sum(b==p for a,b,p in tests)
            incorrect = sum(p is not None and b!=p for a,b,p in tests)
            results[d] = dict(exact=exact, incorrect=incorrect, unforced=4-exact-incorrect)
            if detailed:
                results[d]["tests"] = tests
        else:
            results[d] = dict(inconsistent=True)
    if detailed:
        full = Fit(edges,minimum)
        forced = {a:full.predict(a) for a in range(83) if a not in used}
        forced = {a:b for a,b in forced.items() if b is not None}
        targets = Counter(b for a,b in edges)
        targets.update(forced.values())
        completion = dict(forced=forced,outside=sorted(a for a,b in forced.items() if b>=83),
                          colliding_targets=sorted(b for b,n in targets.items() if n>1))
        return dict(minimum=minimum,forecast=results,completion=completion)
    return dict(minimum=minimum,forecast=results)


def maps_for(rows, windows):
    def make(left,right):
        pairs = list(dict(zip(left,right,strict=True)).items())
        assert all(dict(pairs)[a]==b for a,b in zip(left,right,strict=True))
        assert len(set(b for a,b in pairs))==len(pairs)
        return pairs

    maps = {f"reg{i}":make(rows[a][p:p+n],rows[b][q:q+n])
            for i,(a,p,b,q,n) in enumerate(windows)}
    for gap in (11,12):
        blocks = [[rows[n][s+k+2*(n=="W1" and k>=gap)] for k in range(24)]
                  for n,s in (("E2",45),("E2",80),("W1",40),("W1",70))]
        for j,block in enumerate(blocks[1:]):
            maps[f"gap{gap}_{j}"] = make(blocks[0],block)
    inverse = {b:a for a,b in maps["reg2"]}
    maps["relative"] = [(a,inverse[b]) for a,b in maps["reg1"] if b in inverse]
    return maps


def fixed_first(edges):
    fixed = [(a,b) for a,b in edges if a==b]
    moving = [(a,b) for a,b in edges if a!=b]
    assert len(fixed)==20 and len(moving)==1
    return {d:dict(rank=len(fit.basis),moving=[[a,b,fit.predict(a)] for a,b in moving])
            for d in range(1,5) if (fit:=Fit(fixed,d)).valid}


def main():
    source = ROOT/"data/corpus.json"
    coords = ROOT/"experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows = json.loads(coords.read_bytes())["maximal"]
    maps = maps_for(rows,windows)
    plant = [(x,number((a,b,(c+a*b)%5))) for x,(a,b,c) in enumerate(map(digits,range(125)))]
    train = [e for e in plant if sum(digits(e[0]))%5 != 0]
    reserve = [e for e in plant if sum(digits(e[0]))%5 == 0]
    assert not Fit(train,1).valid
    true = Fit(train,2)
    assert true.valid and all(true.predict(a)==b for a,b in reserve)
    actual = {name:evaluate(edges,True) for name,edges in maps.items()}
    fixed = fixed_first(maps["relative"])
    rng = Random(49605)
    controls = []
    for i in range(32):
        labels = rng.sample(range(83),83)
        changed = {name:[(labels[a],labels[b]) for a,b in edges] for name,edges in maps.items()}
        controls.append(dict(labels=labels,maps={n:evaluate(e) for n,e in changed.items()},
                             relative=fixed_first(changed["relative"])))
    paths = (source,coords,HERE/"PLAN.md",Path(__file__))
    result = dict(maps=maps,actual=actual,relative=fixed,controls=controls,plant_reserve=len(reserve),
                  hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    print({n:(v["minimum"],len(v["completion"]["forced"])) for n,v in actual.items()})
    print("Relative fixed-first",fixed)


if __name__=="__main__":
    main()
