"""Delimiter deletion and exact short-return count under independent reset alphabets."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
import hashlib
import json
from pathlib import Path


def distribution(edges, n):
    # A consistent set of r specified matches in a uniform permutation has
    # probability 1/(n falling r). Repeated edges contribute their multiplicity.
    items = list(Counter(edges).items())
    accum = Counter()
    def visit(i,left,right,coeff,den):
        if i==len(items):
            for degree,value in coeff.items():
                accum[degree] += Fraction(value,den)
            return
        (a,b),w = items[i]
        visit(i+1,left,right,coeff,den)
        if a not in left and b not in right:
            poly = Counter()
            for degree,value in coeff.items():
                poly[degree+w] += value
                poly[degree] -= value
            visit(i+1,left|{a},right|{b},poly,den*(n-len(left)))
    visit(0,set(),set(),{0:1},1)
    assert sum(accum.values())==1 and min(accum.values())>=0
    return accum


def product(a,b):
    out = Counter()
    for i,x in a.items():
        for j,y in b.items():
            out[i+j] += x*y
    return out


def main():
    source = Path(__file__).resolve().parents[1]/'data/corpus.json'
    obj = json.loads(source.read_bytes())
    data = obj['full']
    assert all(x!=y for p in data.values() for x,y in zip(p,p[1:]))
    doubles = {}
    for c in range(83):
        cases = [(name,i-1,i+1,p[i-1]) for name,p in data.items()
                 for i in range(1,len(p)-1) if p[i]==c and p[i-1]==p[i+1]]
        actual = sum(sum(x==y for x,y in zip(q,q[1:])) for p in data.values()
                     for q in [[v for v in p if v!=c]])
        assert actual==len(cases)
        if cases:
            doubles[c]=cases
    plant = [(0,1),(0,1),(0,2),(2,0),(1,2)]
    brute = Counter(sum(a==perm[b] for a,b in plant) for perm in permutations(range(4)))
    assert distribution(plant,4)=={i:Fraction(v,24) for i,v in brute.items()}
    checks=[]
    for lag in (1,4):
        groups = {}
        hits = []
        for name,p in data.items():
            for t,c in enumerate(p):
                if c:continue
                key = 'E1/W1' if name in ('E1','W1') else name
                edges = groups.setdefault(key,[])
                for i in range(1,lag+1):
                    for j in range(1,lag+2-i):
                        a,b = p[t-i],p[t+j]
                        assert a!=0 and b!=0 and t>=i and t+j<len(p)
                        edges.append((a,b))
                        if a==b:hits.append([name,t-i,t+j,a])
        probs=Counter({0:Fraction(1)})
        for edges in groups.values():
            probs=product(probs,distribution(edges,82))
        checks.append(dict(lag=lag,comparisons=sum(map(len,groups.values())),hits=hits,
                           expected=float(sum(i*q for i,q in probs.items())),
                           p_zero=float(probs[0]),p_at_least_observed=float(sum(
                               q for i,q in probs.items() if i>=len(hits))),
                           pmf={i:str(q) for i,q in probs.items() if q}))
    def both(rows):
        single = set(range(83))-set(c for row in rows for c,n in Counter(row).items() if n>1)
        centers = {y for row in rows for x,y,z in zip(row,row[1:],row[2:]) if x==z}
        return single & centers
    observed = sorted(both(data.values()))
    controls = []
    folder = Path(__file__).parent/'rare_label_global'
    samples = [folder/f'case{k}.sample' for k in (0,1)]
    for sample in samples:
        counts = Counter()
        with sample.open() as stream:
            for index in range(0,50000,500):
                assert int(next(stream))==index
                rows = [list(map(int,next(stream).split())) for _ in data]
                assert list(map(len,rows)) == list(map(len,data.values()))
                assert all(x!=y for row in rows for x,y in zip(row,row[1:]))
                matches = both(rows)
                counts['any'] += bool(matches)
                counts['zero'] += 0 in matches
                counts['draws'] += 1
            assert not stream.read().strip()
        controls.append(dict(counts))
    return dict(coords=obj['coordinates'],deletion_doubles=doubles,reset=checks,
                both_observed=observed,occupancy_junction_controls=controls,
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [source,Path(__file__),*samples]})


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
