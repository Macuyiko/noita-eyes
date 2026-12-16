"""Check raw-coordinate linear certificates and physical controls."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def coords(spans, trim, drop):
    for j, (p,a,q,b,n) in enumerate(spans):
        if j != drop:
            yield from (((p,a+i),(q,b+i)) for i in range(trim,n))


def relation(rows, offsets, pair, slope):
    terms = []
    for sign, (panel,t) in zip((1,-1),pair):
        x,y = rows[panel][t-1:t+1]
        phase = (offsets[panel]+t) % 2
        if slope is None:
            terms.extend(((2*phase*P+y,sign),((2*phase+1)*P+x,-sign)))
        else:
            terms.extend((((1-phase)*P+y,sign),(phase*P+x,-sign*slope)))
    return terms


def check_proof(equations, case):
    assert case["kind"] == "chart"
    totals = Counter()
    width = len(equations)
    assert len(case["proof"]) == len({i for i,_ in case["proof"]})
    for i, weight in case["proof"]:
        assert 0 <= i < width and 0 < weight < P
        for x, v in equations[i]:
            totals[x] += weight*v
    a,b = case["pair"]
    assert a//P == b//P and 0 <= a < b
    assert {x:v%P for x,v in totals.items() if v%P} == {a:P-1,b:1}


def check_plants(independent, linked):
    hashed = {}
    for i, plant in enumerate(independent+linked):
        if i < len(independent):
            a,b,c,d = plant["tables"]
            destination, origin = (a,c), (b,d)
            support = set(range(46,P))
        else:
            ranks = plant["q"]
            destination = ranks[::-1]
            origin = [[p*x%P for x in chart] for p,chart in zip(plant["slopes"],ranks)]
            support = set(plant["support"])
        assert len(support) == 37
        assert all(sorted(chart)==list(range(P)) for chart in (*destination,*origin))
        for phase in range(2):
            for u in support:
                permutation = [destination[phase].index((z+u)%P) for z in origin[phase]]
                assert sorted(permutation) == list(range(P))
                assert all(x != y for x,y in enumerate(permutation))
        decoded = {}
        assert sum(map(len,plant["rows"].values())) == 1036
        for name,row in plant["rows"].items():
            for t in range(1,len(row)):
                phase = (t+plant["phases"][name])%2
                u = (destination[phase][row[t]]-origin[phase][row[t-1]])%P
                assert u in support
                decoded[name,t] = u
        for left, right in plant["ties"]:
            assert decoded[tuple(left)] == decoded[tuple(right)]
        assert len(decoded) == 1027
        hashed[plant["seed"]] = sha256(json.dumps(
            [destination,origin,sorted(support),plant["phases"]],separators=(",",":")).encode()).hexdigest()
    return hashed


def main():
    path = ROOT/"data/corpus.json"
    rows = json.loads(path.read_bytes())["full"]
    data = json.loads((HERE/"result.json").read_bytes())
    linked = json.loads((HERE/"linked.json").read_bytes())
    assert sum(map(len,rows.values())) == 1036
    assert data["hashes"]["corpus"] == linked["corpus_sha256"] == sha(path)
    assert data["hashes"]["run"] == sha(HERE/"run.py") and linked["source_sha256"] == sha(HERE/"linked.py")
    source = ROOT/"experiments/large_eye_orbits/result.json"
    assert data["hashes"]["spans"] == sha(source)
    spans = json.loads(source.read_bytes())["spans"][:8]
    assert data["spans"] == spans and linked["prior_sha256"] == sha(HERE/"result.json")
    active = [name for name in rows if any(name in (p,q) for p,_,q,_,_ in spans)]
    patterns = {(0,*v) for v in product(range(2),repeat=len(active)-1)}
    coverage = defaultdict(set)
    survivor = set()
    proofs = 0
    for case in data["cases"]:
        policy = (case["trim"],case["drop"])
        offsets = case["phases"]
        phase_key = tuple(offsets[p] for p in active)
        assert phase_key not in coverage[policy]
        coverage[policy].add(phase_key)
        if case["kind"] != "open":
            check_proof([relation(rows,offsets,pair,None) for pair in coords(spans,*policy)],case)
            proofs += 1
        elif policy[1] == -1:
            survivor.add((policy[0],phase_key))
    assert set(coverage) == set(product(range(2),range(-1,8)))
    assert all(s == patterns for s in coverage.values())
    assert Counter(i for i,_ in survivor) == {0:6,1:12}
    inspected = set()
    for case in linked["cases"]:
        t,r,phase = (case[k] for k in ("trim","slope","phases"))
        token = ((t,tuple(phase[p] for p in active)),r)
        assert token not in inspected
        inspected.add(token)
        check_proof([relation(rows,phase,pair,r) for pair in coords(spans,t,-1)],case)
        proofs += 1
    assert inspected == set(product(survivor,range(1,P)))
    assert linked["diamond"] == [[40,47,44],[47,47,19],[41,44,48],[44,19,48]]
    for t, x, y in linked["diamond"]:
        assert rows["E1"][t:t+2] == rows["W1"][t:t+2] == [x,y]
        assert (("E1",t+1),("W1",t+1)) in set(coords(spans,1,-1))
    plants = check_plants(data["plants"], linked["plants"])
    receipt = dict(status="PASS", certificates=proofs, equal_slope_cases=len(inspected), plant_key_sha256=plants,
                   audit_sha256=sha(Path(__file__)), independent_sha256=sha(HERE/"result.json"),
                   linked_sha256=sha(HERE/"linked.json"))
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
