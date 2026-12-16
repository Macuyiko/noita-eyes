"""Look for exact obstructions to a phase-specific difference of eye ranks."""

from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random


P = 83
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
SPANS = ROOT/"experiments/large_eye_orbits/result.json"
INV = [0] + [pow(x, -1, P) for x in range(1,P)]


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def add(a, b, scale):
    for i, v in b.items():
        new = (a.get(i, 0) + scale*v) % P
        if new:
            a[i] = new
        else:
            a.pop(i, None)


def edge(phase, prev, eye):
    return {(2*phase)*P+eye: 1, (2*phase+1)*P+prev: P-1}


def subtract(a, b):
    value = a.copy()
    add(value, b, -1)
    return value


class Linear:
    def __init__(self, equations):
        self.rows = {}
        for i, row in enumerate(equations):
            terms = {i: 1}
            reduced = self.reduce(row, terms)
            if reduced:
                pivot = min(reduced)
                d = INV[reduced[pivot]]
                self.rows[pivot] = ({k: d*v % P for k,v in reduced.items()},
                                    {k: d*v % P for k,v in terms.items()})
        self.order = sorted(self.rows)

    def reduce(self, form, terms=None):
        a = form.copy()
        for i in sorted(self.rows) if terms is not None else self.order:
            weight = a.get(i, 0)
            if weight:
                row, reasons = self.rows[i]
                add(a, row, -weight)
                if terms is not None:
                    add(terms, reasons, -weight)
        return a

    def certificate(self, target):
        terms = {}
        assert not self.reduce(target, terms)
        return sorted((i, -v % P) for i,v in terms.items())


def analyze(equations, observed):
    linear = Linear(equations)
    for chart in range(4):
        projections = {}
        for eye in range(P):
            i = chart*P+eye
            signature = tuple(sorted(linear.reduce({i:1}).items()))
            if signature in projections:
                j = projections[signature]
                return dict(rank=len(linear.rows), kind="chart", pair=[j,i],
                            proof=linear.certificate({i:1,j:P-1}))
            projections[signature] = i
    diagonals = {tuple(sorted(linear.reduce(edge(phase,eye,eye)).items())): (phase,eye)
                 for phase,eye in product(range(2),range(P))}
    # Every observed input is available at every state, including the other
    # phase. An equality to a diagonal value would force a forbidden double.
    for item in observed:
        p,a,b = item
        actual = edge(p,a,b)
        partner = diagonals.get(tuple(sorted(linear.reduce(actual).items())))
        if partner is not None:
            q,x = partner
            return dict(rank=len(linear.rows), kind="double", observed=list(item), diagonal=[q,x],
                        proof=linear.certificate(subtract(actual,edge(q,x,x))))
    return dict(rank=len(linear.rows), kind="open")


def get_edge(rows, phases, pos):
    name,t = pos
    return (t+phases[name])%2, rows[name][t-1], rows[name][t]


def equations(rows, phases, ties):
    return [subtract(*(edge(*get_edge(rows,phases,pos)) for pos in pair)) for pair in ties]


def positions(spans, trim, dropped):
    return [((p,a+i),(q,b+i)) for j,(p,a,q,b,n) in enumerate(spans) if j != dropped
            for i in range(trim,n)]


def plant(seed, source):
    rng = random.Random(seed)
    outputs = [rng.sample(range(P),P) for _ in range(2)]
    shifts = [rng.randrange(46) for _ in range(2)]
    inputs = [[(v-shifts[p]) % P for v in outputs[p]] for p in range(2)]
    reverse = [{v:i for i,v in enumerate(q)} for q in outputs]
    rows = {}
    phases = {}
    groups = defaultdict(list)
    for name, row in source.items():
        phases[name] = rng.randrange(2)
        cells = [rng.randrange(P)]
        for t in range(1,len(row)):
            s = rng.randrange(46,83)
            p = (t+phases[name])%2
            cells.append(reverse[p][(inputs[p][cells[-1]]+s)%P])
            groups[s].append((name,t))
        rows[name] = cells
    ties = [(items[0],x) for items in groups.values() for x in items[1:]]
    obs = set(get_edge(rows,phases,(name,t)) for name,row in rows.items() for t in range(1,len(row)))
    good = analyze(equations(rows,phases,ties),sorted(obs))
    assert good["kind"] == "open"
    return dict(seed=seed, rows=rows, phases=phases, tables=[outputs[0],inputs[0],outputs[1],inputs[1]],
                shifts=shifts, ties=ties, result=good)


def main():
    raw = json.loads(CORPUS.read_bytes())["full"]
    assert sum(map(len,raw.values())) == 1036
    earlier = json.loads(SPANS.read_bytes())
    assert earlier["corpus_sha256"] == sha(CORPUS)
    spans = earlier["spans"][:8]
    active = [name for name in raw if any(name in (p,q) for p,_,q,_,_ in spans)]
    plants = [plant(seed,raw) for seed in (110801,110802)]
    cases = []
    # All 32 relative phase settings, both entry policies, all eight maps
    # or one dropped map. Untied panel phases are relaxed in the double test.
    for trim, drop in product(range(2),range(-1,8)):
        ties = positions(spans,trim,drop)
        for rest in product(range(2),repeat=len(active)-1):
            offsets = dict(zip(active, (0,*rest)))
            phases = dict.fromkeys(raw,0) | offsets
            observed = {get_edge(raw,phases,(name,t)) for name in active
                        for t in range(2,len(raw[name]))}
            # Using only raw>=2 transitions gives an obstruction valid in
            # both frames. Equality rows are identical across the two frames.
            result = analyze(equations(raw,phases,ties),sorted(observed))
            cases.append(dict(trim=trim, drop=drop, phases=offsets, **result))
        counts = {k:sum(c["kind"]==k for c in cases[-32:]) for k in ("chart","double","open")}
        print(trim, drop, counts, flush=True)
    result = dict(hashes=dict(corpus=sha(CORPUS), spans=sha(SPANS), run=sha(Path(__file__))),
                  spans=spans, plants=plants, cases=cases,
                  coordinates="zero-based, header-inclusive, half-open", prior_exposure=True)
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
