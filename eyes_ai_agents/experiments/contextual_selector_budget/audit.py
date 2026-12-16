import gzip
import hashlib
import itertools
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent / "fixed_selector_repairs"
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def components(vertices, edges):
    adjacent = defaultdict(set)
    for a, b in edges:
        adjacent[a].add(b)
        adjacent[b].add(a)
    pending = set(vertices)
    while pending:
        visits = [pending.pop()]
        for a in visits:
            fresh = adjacent[a] & pending
            pending -= fresh
            visits.extend(fresh)
        yield frozenset(visits)


def allowance(proof, budget):
    price, scarcity = proof["prices"], proof["rho"]
    return sum(price) + (9+budget)*scarcity + sum(sorted(price, reverse=True)[:budget])


def replay_checker(check, proof, graph):
    baseline = (sum(proof["prices"])+9*proof["rho"])//proof["scale"]
    return check(dict(proof, upper=baseline), graph)


def alternating(facts, tied, panels):
    hist = Counter()
    best = []
    common = None
    for flips in itertools.product((0, 1), repeat=len(panels)-1):
        phase = dict(zip(panels, (0, *flips), strict=True))
        edges = [((facts[(p, i)], (i+phase[p]) % 2),
                  (facts[(q, j)], (j+phase[q]) % 2)) for (p,i),(q,j) in tied]
        groups = [{c for c, _ in g} for g in components(itertools.product(range(N), (0, 1)), edges)]
        singles = Counter(next(iter(g)) for g in groups if len(g) == 1)
        total = sum(singles.values())
        pairs = min(total//2, total-max(singles.values(), default=0))
        capacity = len(groups)-total+pairs
        hist[capacity] += 1
        if not any(flips):
            common = capacity
        if capacity == max(hist):
            best.append([capacity, list(flips)])
    maximum = max(hist)
    return dict(distribution=sorted(hist.items()), maximum=maximum, common_reset=common,
                maximizing_flips=[v for k,v in best if k == maximum])


def audit_case(raw, record, prior, old, check):
    rows = json.loads(raw)["full"]
    facts = {(p, i): c for p, r in rows.items() for i, c in enumerate(r)}
    trim = record["trim"]
    paired = list(( (p, a+i), (q, b+i) ) for p, a, q, b, n in prior["spans"] for i in range(trim, n))
    known = set(components(facts, paired))
    saved = record["mandatory_pieces"]
    pieces = [list(map(tuple, g)) for g in saved]
    assert len(known) == len(pieces) and known == set(map(frozenset, pieces))
    required = Counter(tuple(sorted((facts[a], facts[b]))) for a,b in paired if facts[a] != facts[b])
    expected = next(c for c in prior["cases"] if c["tag"] == f"target37_{trim}")
    assert required == Counter({(a,b): w for a,b,w in expected["weighted"] if a != b})
    saturated = Counter(pair for piece in pieces for pair in itertools.combinations(
        sorted({facts[p] for p in piece}), 2))
    merged = sorted(map(len, components(range(N), set(required))))
    assert merged == [1, 2, 80]
    floor = 37-len(merged)

    proof = old["cases"][f"target37_{trim}"]["proof"]
    assert check(proof, required) == proof["upper"]
    early = next(n for n in range(N+1) if allowance(proof, n) >= sum(required.values())*proof["scale"])
    assert early == record["earlier_lower"]
    floor = max(floor, early)

    certified = [(required, proof)]
    for source, graph in (("repriced", required), ("closure_prices", saturated)):
        for p in record[source]:
            if p is None:
                continue
            replay_checker(check, p, graph)
            assert p["upper"] == allowance(p, p["budget"])
            if p["upper"] < sum(graph.values())*p["scale"]:
                floor = max(floor, p["budget"]+1)
            if source == "repriced":
                certified.append((graph, p))

    example = record["witness"]
    palettes = [set(p) for p in example["palettes"]]
    assignment = example["assignment"]
    assert len(palettes) == 37 and all(len(p) >= 2 for p in palettes)
    assert len(assignment) == len(pieces) and set(assignment) == set(range(37))
    assert all({facts[p] for p in g} <= palettes[i] for g, i in zip(pieces, assignment, strict=True))
    frequencies = Counter(c for p in palettes for c in p)
    assert set(frequencies) == set(range(N)) and max(frequencies.values()) == 2
    assert sum(n == 2 for n in frequencies.values()) == example["ambiguity"]
    assert floor <= example["ambiguity"]
    robustness = [[n, max(0, max(sum(graph.values())-allowance(p, n)//p["scale"] for graph,p in certified))]
                  for n in (0, 8, 16, 24, 32)]
    triple = runpy.run_path(str(HERE / "phase3.py"))["witness"](json.loads(raw), paired)
    assert triple is not None
    table = triple["table"]
    phase = dict(zip(rows, triple["phase"], strict=True))
    assert set(map(len, table)) == {3} and len(table) == N
    assert all(len(set(t)) <= 2 for t in table)
    live = set(k for t in table for k in t)
    assert live == set(range(37))
    assert all(sum(k in t for t in table) >= 2 for k in live)
    meaning = {(p,i): table[c][(i+phase[p]) % 3] for (p,i),c in facts.items()}
    assert all(meaning[a] == meaning[b] for a,b in paired)
    triple["observed_selectors"] = len(set(meaning.values()))
    triple["ambiguous_eyes"] = sum(len(set(t)) == 2 for t in table)
    return dict(trim=trim, raw_ties=len(paired), occurrence_components=len(pieces),
                closure_edges=len(saturated), closure_weight=sum(saturated.values()),
                ambiguity_lower=floor, witness=example["ambiguity"], raw_repair_lower=robustness,
                alternating_clock=alternating(facts, paired, list(rows)), three_phase_witness=triple)


def main():
    base = runpy.run_path(str(PRIOR / "audit.py"))
    raw = (ROOT / "data/corpus.json").read_bytes()
    prior = (PRIOR / "result.json").read_bytes()
    old = (PRIOR / "tightened.json.gz").read_bytes()
    packet = (HERE / "result.json.gz").read_bytes()
    result = json.loads(gzip.decompress(packet))
    assert result["corpus_sha256"] == sha(raw)
    assert result["prior_sha256"] == sha(prior) and result["original_proofs_sha256"] == sha(old)
    assert result["source_sha256"] == sha((HERE / "run.py").read_bytes())
    assert result["prior_source_sha256"] == sha((PRIOR / "tighten.py").read_bytes())
    summaries = [audit_case(raw, r, json.loads(prior), json.loads(gzip.decompress(old)), base["replay_flow"])
                 for r in result["cases"]]
    for s in summaries:
        print(s["trim"], s["ambiguity_lower"], s["witness"], s["alternating_clock"]["maximum"],
              {k:v for k,v in s["three_phase_witness"].items() if k != "table"}, flush=True)
    receipt = dict(status="PASS", result_sha256=sha(packet), source_sha256=sha(Path(__file__).read_bytes()),
                   phase3_sha256=sha((HERE / "phase3.py").read_bytes()),
                   verifier_sha256=sha((PRIOR / "audit.py").read_bytes()), cases=summaries)
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
