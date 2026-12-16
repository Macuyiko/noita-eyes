import gzip
import hashlib
import json
import math
import random
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linprog


HERE = Path(__file__).resolve().parent
N = 83
SCALE = 1000
ITERATIONS = 16
STEPS = 25000


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def flow_graph(edges, prices, extra):
    graph = nx.DiGraph()
    capacity = sum(edges.values())*SCALE
    ceiling = capacity + sum(prices) + N*extra + 1
    for i, ((a, b), w) in enumerate(sorted(edges.items())):
        node = N+i
        graph.add_edge(-1, node, capacity=w*SCALE)
        graph.add_edge(node, a, capacity=ceiling)
        graph.add_edge(node, b, capacity=ceiling)
    for a, p in enumerate(prices):
        graph.add_edge(a, -2, capacity=p+extra)
    return graph, capacity, ceiling


def sweep(edges, prices, extra, proofs=False):
    g, total, ceiling = flow_graph(edges, prices, extra)
    threshold = total + 2*extra
    violations = set()
    certificates = []
    for a, b in sorted(edges):
        g.add_edge(-1, a, capacity=ceiling)
        g.add_edge(-1, b, capacity=ceiling)
        if proofs:
            value, flow = nx.maximum_flow(g, -1, -2)
            assert value >= threshold
            arcs = [[i, j, w] for i, branch in flow.items() for j, w in branch.items() if w]
            certificates.append([a, b, value, arcs])
        else:
            value, sides = nx.minimum_cut(g, -1, -2)
            if value < threshold:
                group = tuple(sorted(i for i in sides[0] if 0 <= i < N))
                assert len(group) >= 2
                violations.add(group)
        g.remove_edge(-1, a)
        g.remove_edge(-1, b)
    return certificates if proofs else violations


def price(items):
    edges = {(a,b): w for a,b,w in items if a != b}
    known = set(edges)
    trace = []
    extra = N - 2*37
    for _ in range(ITERATIONS):
        rhs = [-sum(edges.get((a,b), 0) for i, a in enumerate(g) for b in g[i+1:]) for g in sorted(known)]
        matrix = np.zeros((len(known), N+1), dtype=np.int64)
        for row, g in enumerate(sorted(known)):
            matrix[row, list(g)] = -1
            matrix[row, -1] = 2-len(g)
        sol = linprog([1]*N + [extra], A_ub=matrix, b_ub=rhs, bounds=(0, None), method="highs")
        assert sol.success
        cents = [max(0, math.ceil(SCALE*x - 1e-9)) for x in sol.x]
        candidates = sweep(edges, cents[:-1], cents[-1])
        trace.append([len(known), sol.fun, len(candidates)])
        if not candidates:
            break
        assert candidates - known
        known |= candidates
    else:
        # Larger rho only strengthens every constraint of size above two.
        while sweep(edges, cents[:-1], cents[-1]):
            cents[-1] += SCALE
    prices, rho = cents[:-1], cents[-1]
    proof = sweep(edges, prices, rho, proofs=True)
    upper = (sum(prices) + extra*rho)//SCALE
    return dict(prices=prices, rho=rho, scale=SCALE, upper=upper, trace=trace, flows=proof)


def improve(case):
    rng = random.Random(109700 + case["count"]*3 + case["trim"])
    weights = [[0]*N for _ in range(N)]
    for a, b, w in case["weighted"]:
        if a != b:
            weights[a][b] = weights[b][a] = w
    initial = case["groups"]
    best = [list(g) for g in initial]
    best_score = case["kept_nonloops"]
    for _ in range(8):
        groups = [list(g) for g in best]
        value = best_score
        for step in range(STEPS):
            i, j = rng.sample(range(len(groups)), 2)
            g, h = groups[i], groups[j]
            a = rng.choice(g)
            if len(g) > case["minimum"] and rng.randrange(3) == 0:
                delta = sum(weights[a][c] for c in h) - sum(weights[a][c] for c in g)
                change = (a, None)
            else:
                b = rng.choice(h)
                delta = sum(weights[a][c]-weights[b][c] for c in h)
                delta += sum(weights[b][c]-weights[a][c] for c in g) - 2*weights[a][b]
                change = (a, b)
            temperature = 1.4*(1-step/STEPS) + 0.05
            if delta < 0 and rng.random() >= math.exp(delta/temperature):
                continue
            a, b = change
            g.remove(a)
            h.append(a)
            if b is not None:
                h.remove(b)
                g.append(b)
            value += delta
            if value > best_score:
                best_score = value
                best = [list(p) for p in groups]
    actual = sum(weights[a][b] for p in best for i, a in enumerate(p) for b in p[i+1:])
    assert actual == best_score
    return dict(kept=best_score, groups=best)


def main():
    raw = (HERE / "result.json").read_bytes()
    base = json.loads(raw)
    output = {}
    for case in base["cases"]:
        if "trim" not in case:
            continue
        witness = improve(case)
        record = dict(witness=witness)
        if case["count"] == 37:
            record["proof"] = price(case["weighted"])
        output[case["tag"]] = record
        print(case["tag"], witness["kept"], record.get("proof", {}).get("upper"), flush=True)
    result = dict(prior_sha256=sha(raw), source_sha256=sha(Path(__file__).read_bytes()), cases=output)
    packed = gzip.compress(json.dumps(result, separators=(",", ":")).encode(), mtime=0)
    (HERE / "tightened.json.gz").write_bytes(packed)


if __name__ == "__main__":
    main()
