"""Restrict the phase-specific rank differences to two linked charts."""

from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import random

from run import CORPUS, HERE, P, Linear, add, edge, get_edge, positions, sha, subtract


def form(transition, slopes):
    phase,x,y = transition
    return {(1-phase)*P+y:1, phase*P+x:-slopes[phase] % P}


def screen(rows, phases, ties, slopes, observed):
    equations = [subtract(*(form(get_edge(rows,phases,pos),slopes) for pos in pair))
                 for pair in ties]
    linear = Linear(equations)
    for base in (0,P):
        by_value = {}
        for i in range(base,base+P):
            projected = tuple(sorted(linear.reduce({i:1}).items()))
            if projected in by_value:
                j = by_value[projected]
                return dict(kind="chart", pair=[j,i], proof=linear.certificate({i:1,j:P-1}))
            by_value[projected] = i
    blocked = {}
    for phase,x in product(range(2),range(P)):
        item = (phase,x,x)
        blocked[tuple(sorted(linear.reduce(form(item,slopes)).items()))] = item
    for item in observed:
        f = form(item,slopes)
        diagonal = blocked.get(tuple(sorted(linear.reduce(f).items())))
        if diagonal:
            return dict(kind="double", observed=item, diagonal=diagonal,
                        proof=linear.certificate(subtract(f,form(diagonal,slopes))))
    return dict(kind="open")


def plant(seed, slopes, source):
    rng = random.Random(seed)
    first = rng.sample(range(P),P)
    shift = rng.randrange(P)
    q = [first, [(slopes[0]*i+shift)%P for i in first]]
    inverse = [{z:i for i,z in enumerate(chart)} for chart in q]
    blocked = {(q[1-p][x]-slopes[p]*q[p][x])%P for p,x in product(range(2),range(P))}
    support = rng.sample(sorted(set(range(P))-blocked),37)
    groups = defaultdict(list)
    rows = {}
    phases = {}
    for name,row in source.items():
        cells = [rng.randrange(P)]
        phases[name] = rng.randrange(2)
        for t in range(1,len(row)):
            p = (t+phases[name])%2
            u = rng.choice(support)
            cells.append(inverse[1-p][(slopes[p]*q[p][cells[-1]]+u)%P])
            groups[u].append((name,t))
        rows[name] = cells
    ties = [(group[0],cell) for group in groups.values() for cell in group[1:]]
    observed = sorted({get_edge(rows,phases,(name,t)) for name,r in rows.items() for t in range(1,len(r))})
    result = screen(rows,phases,ties,slopes,observed)
    assert result["kind"] == "open"
    return dict(seed=seed, slopes=slopes, q=q, support=support, rows=rows, phases=phases, ties=ties)


def main():
    source = HERE/"result.json"
    prior = json.loads(source.read_bytes())
    rows = json.loads(CORPUS.read_bytes())["full"]
    assert prior["hashes"]["corpus"] == sha(CORPUS)
    plants = [plant(110811,(82,82),rows), plant(110812,(7,pow(7,-1,P)),rows)]
    # The four common transitions force q0(44)=q0(19) and q1(44)=q1(19)
    # whenever the two multipliers differ. Verify their raw positions.
    diamond = [(40,47,44),(47,47,19),(41,44,48),(44,19,48)]
    assert all(rows[p][t:t+2] == [x,y] for p in ("E1","W1") for t,x,y in diamond)
    cases = []
    for prior_case in prior["cases"]:
        if prior_case["kind"] != "open" or prior_case["drop"] != -1:
            continue
        trim,phases = (prior_case[k] for k in ("trim","phases"))
        assert phases["E1"] != phases["W1"]
        ties = positions(prior["spans"],trim,-1)
        observed = sorted({get_edge(rows,phases,(name,t)) for name in phases for t in range(2,len(rows[name]))})
        counts = defaultdict(int)
        for r in range(1,P):
            found = screen(rows,phases,ties,(r,r),observed)
            counts[found["kind"]] += 1
            cases.append(dict(trim=trim, phases=phases, slope=r, **found))
        print(trim, phases, dict(counts), flush=True)
    result = dict(prior_sha256=sha(source), corpus_sha256=sha(CORPUS), source_sha256=sha(Path(__file__)),
                  diamond=diamond, plants=plants, cases=cases)
    (HERE/"linked.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
