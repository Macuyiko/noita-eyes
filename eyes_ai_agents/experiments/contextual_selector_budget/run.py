import gzip
import hashlib
import itertools
import json
import math
import runpy
from collections import Counter
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linprog


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.parent / "fixed_selector_repairs"
N = 83
SCALE = 1000
STEPS = 10


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def groups(rows, spans, trim):
    graph = nx.Graph()
    graph.add_nodes_from((p, i) for p, row in rows.items() for i in range(len(row)))
    for p, a, q, b, n in spans:
        graph.add_edges_from(((p, a+i), (q, b+i)) for i in range(trim, n))
    return [sorted(g) for g in nx.connected_components(graph)]


def witness(rows, components):
    labels = [{rows[p][i] for p, i in g} for g in components]
    graph = nx.Graph()
    graph.add_nodes_from(range(N))
    graph.add_edges_from(pair for names in labels for pair in itertools.combinations(sorted(names), 2))
    blocks = sorted((sorted(g) for g in nx.connected_components(graph)), key=len, reverse=True)
    assert list(map(len, blocks)) == [80, 2, 1]
    main, pair, lone = map(set, blocks)
    q = list(lone | {min(pair)})
    pendant = []
    for at in nx.articulation_points(graph.subgraph(main)):
        for part in nx.connected_components(graph.subgraph(main-{at})):
            if len(part) <= 6:
                pendant.append((at, sorted(part)))
    pendant.sort(key=lambda p: (len(p[1]), p))
    used = set()
    side = []
    for at, part in pendant:
        s = {at, *part}
        if s & used:
            continue
        if len(used | s) - 2*(len(side)+1) > len(main)-68:
            continue
        used |= s
        side.append((sorted(s), set(part)))
    free = sorted(main - used)
    need = 34-len(side)
    assert len(free) >= 2*need
    side.extend((free[2*i:2*i+2], set()) for i in range(need))
    assert len(side) == 34
    core = main - {x for _, p in side for x in p}
    palettes = [sorted(core), sorted(pair), sorted(q), *[g for g, _ in side]]
    allowed = [set(g) for g in palettes]
    choices = []
    for names in labels:
        fitting = [k for k, p in enumerate(allowed) if names <= p]
        assert fitting
        choices.append(fitting[0])
    # Every palette also has at least one observed cell assigned to it.
    for k in range(3, len(allowed)):
        if k in choices:
            continue
        chosen = next(i for i, names in enumerate(labels) if len(names) == 1 and names <= allowed[k])
        choices[chosen] = k
    assert set(choices) == set(range(37))
    return dict(palettes=palettes, assignment=choices, ambiguity=sum(
        sum(c in p for p in allowed) == 2 for c in range(N)), branches=len(pendant),
                stripped_from_core=sorted(main-core))


def bound_at(edges, budget, flow):
    """Find prices minimizing a bound on equality weight with limited duplication."""
    known = set(edges)
    trace = []
    value = [1]*N + [9+budget, budget] + [1]*N
    dimension = len(value)
    penalty = np.zeros((N, dimension))
    for i in range(N):
        penalty[i,i] = 1
        penalty[i,N+1] = penalty[i,N+2+i] = -1
    for _ in range(STEPS):
        matrix = np.zeros((len(known), dimension))
        rhs = []
        for i, g in enumerate(sorted(known)):
            matrix[i, list(g)] = -1
            matrix[i, N] = 2-len(g)
            rhs.append(-sum(edges.get((a,b), 0) for a,b in itertools.combinations(g, 2)))
        solved = linprog(value, A_ub=np.vstack((matrix, penalty)), b_ub=rhs+[0]*N, bounds=(0,None),
                         method="highs")
        assert solved.success
        prices = [int(math.ceil(max(0, SCALE*q-1e-9))) for q in solved.x[:N+1]]
        candidates = flow["sweep"](edges, prices[:-1], prices[-1])
        trace.append([len(known), solved.fun, len(candidates)])
        if not candidates:
            break
        known |= candidates
    else:
        return None
    p, rho = prices[:-1], prices[-1]
    upper = sum(p)+(9+budget)*rho+sum(sorted(p, reverse=True)[:budget])
    proof = flow["sweep"](edges, p, rho, proofs=True)
    return dict(budget=budget, prices=p, rho=rho, scale=SCALE, upper=upper, trace=trace, flows=proof)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    read = (PREVIOUS / "result.json").read_bytes()
    prior = json.loads(read)
    assert prior["corpus_sha256"] == sha(raw)
    source = PREVIOUS / "tighten.py"
    flow = runpy.run_path(str(source))
    original = (PREVIOUS / "tightened.json.gz").read_bytes()
    prior_proofs = json.loads(gzip.decompress(original))
    output = []
    for trim in (0, 1):
        tag = f"target37_{trim}"
        prof = next(c for c in prior["cases"] if c["tag"] == tag)
        edges = {(a,b): w for a,b,w in prof["weighted"] if a != b}
        required = sum(edges.values())*SCALE
        frozen = prior_proofs["cases"][tag]["proof"]
        p, rho = frozen["prices"], frozen["rho"]
        floor = next(n for n in range(N+1)
                     if sum(p)+(9+n)*rho+sum(sorted(p, reverse=True)[:n]) >= required)
        cases = []
        for n in range(floor, floor+3):
            proof = bound_at(edges, n, flow)
            cases.append(proof)
            print("prices", trim, n, None if proof is None else proof["upper"]/SCALE, flush=True)
        pieces = groups(rows, prior["spans"], trim)
        closure = Counter(pair for group in pieces for pair in itertools.combinations(
            sorted({rows[p][i] for p, i in group}), 2))
        enlarged = []
        for n in (38, 40, 42):
            proof = bound_at(closure, n, flow)
            enlarged.append(proof)
            print("closure prices", trim, n, None if proof is None else proof["upper"]/SCALE,
                  sum(closure.values()), flush=True)
        example = witness(rows, pieces)
        print("witness", trim, example["ambiguity"], flush=True)
        output.append(dict(trim=trim, mandatory_pieces=pieces, witness=example,
                           earlier_lower=floor, repriced=cases, closure_prices=enlarged))
    report = dict(corpus_sha256=sha(raw), prior_sha256=sha(read),
                  original_proofs_sha256=sha(original), prior_source_sha256=sha(source.read_bytes()),
                  source_sha256=sha(Path(__file__).read_bytes()), prior_exposure=True,
                  coordinates="zero-based, header-inclusive, half-open", cases=output)
    (HERE / "result.json.gz").write_bytes(gzip.compress(json.dumps(report, separators=(",", ":")).encode(), mtime=0))


if __name__ == "__main__":
    main()
