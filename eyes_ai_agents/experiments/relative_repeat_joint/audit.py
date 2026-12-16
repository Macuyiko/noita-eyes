"""Replay observed paths, rank equations, and all physical affine witnesses."""

import hashlib
import json
import math
from itertools import combinations
from pathlib import Path
import random

import numpy as np

from scan import solve

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
EARLY = [("W1",34),("W1",64),("E2",39),("E2",74)]
LATE = [("E4",68),("W4",71),("E5",69)]


def read(name):
    raw = (HERE/f"{name}.json").read_bytes()
    return json.loads(raw), digest(raw)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def windows(rows, refs, length):
    return [(f"{a}{s}-{b}{t}", dict(zip(rows[a][s:s+length], rows[b][t:t+length], strict=True)))
            for (a,s),(b,t) in combinations(refs,2)]


def validate(start, steps, goal, maps, tags=None):
    state = tuple(start)
    vector = [0]*len(next(iter(tags.values()))) if tags else []
    for pair in steps:
        name, sign = pair[:2]
        relation = maps[name]
        if sign == -1:
            relation = {b:a for a,b in relation.items()}
        state = tuple(relation[x] for x in state)
        if len(pair) == 3:
            assert tuple(pair[2]) == state
        if tags:
            vector = [x+sign*y for x,y in zip(vector,tags[name],strict=True)]
    assert tuple(goal) == state
    return vector


def check_graph(records, groups, width):
    known = {}
    edges = 0
    for level, additions in groups.items():
        reported = records[level]
        counts = {name: math.perm(len(f),width) if len(f) >= width else 0 for name,f in additions.items()}
        assert counts == reported["edges"]
        edges += sum(counts.values())
        known.update(additions)
        if cert := reported["witness"]:
            validate(cert["start"],cert["steps"],cert["goal"],known)
            assert cert["start"][:-1] == cert["goal"][:-1] and cert["start"][-1] != cert["goal"][-1]
    return edges


def check_multiplier(cert, maps, tags):
    start, seq, goal = cert["probe"]
    assert start[0] == goal[0] and start[1] != goal[1]
    assert validate(start,seq,goal,maps,tags) == cert["lift"]
    for prime in (2,41):
        total = [0]*len(cert["lift"])
        for factor, vector, (u, word, v) in cert["linear"][str(prime)]:
            assert u == v and validate(u,word,v,maps,tags) == vector
            total = [(x+factor*y)%prime for x,y in zip(total,vector,strict=True)]
        assert total == [x%prime for x in cert["lift"]]


def ratios(q, w):
    ranks = [q[i] for i in w]
    return [(c-b)*pow((b-a)%P,-1,P)%P for a,b,c in zip(ranks,ranks[1:],ranks[2:])]


def accepts_affine(edges, q):
    u,v = edges[0]
    x,y = edges[1]
    a = (q[y]-q[v])*pow((q[x]-q[u])%P,-1,P)%P
    b = (q[v]-a*q[u])%P
    return all((a*q[j]+b)%P == q[k] for j,k in edges)


def linear_oracle():
    rng = random.Random(114950)
    points = np.indices((P, P, P), dtype=np.int16).reshape(3,-1).astype(np.int32)
    successes = 0
    for i in range(20):
        coefficients = np.array([[rng.randrange(P) for _ in range(3)] for j in range(3)],np.int32)
        rhs = np.array([rng.randrange(P) for _ in range(3)],np.int32)
        if i%4 == 1:
            coefficients[2] = coefficients[1]
            rhs[2] = rhs[1]
        if i%4 == 2:
            coefficients[2] = coefficients[1]
            rhs[2] = (rhs[1]+1)%P
        mask = np.all((coefficients @ points-rhs[:,None])%P == 0,axis=0)
        quantity = int(mask.sum())
        values = np.zeros(3,np.int32)
        found = solve(np.column_stack((coefficients,rhs)),3,values)
        assert found == (2 if quantity == 1 else 1 if quantity else 0)
        if found == 2:
            assert np.array_equal(values,points[:,mask][:,0])
        successes += len(mask)
    return successes


def main():
    result, d0 = read("result")
    extra, d1 = read("multipliers")
    sampled, d2 = read("physical")
    physical, d3 = read("scan")
    for path, h in result["hashes"].items():
        assert digest((ROOT/path).read_bytes()) == h
    for item in (extra,sampled,physical):
        for path,h in item["hashes"].items():
            assert digest(((ROOT/"data" if path == "corpus.json" else HERE)/path).read_bytes()) == h
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = corpus["full"]
    assert sum(map(len,rows.values())) == 1036
    pre = dict(zip(rows["W4"][34:67],rows["E5"][33:66],strict=True))
    early, late = dict(windows(rows,EARLY,23)), dict(windows(rows,LATE,30))
    direct = {k:f for k,f in early.items() if k.startswith("W134-")}
    edges = 0
    for n,name in ((2,"ratio"),(3,"projective")):
        mode = result["results"][name]
        stop = 36+n
        stutter = dict(zip(rows["E1"][34:stop],rows["W1"][34:stop],strict=True))
        groups = dict(early=early,stutter={"stutter":stutter},late=late,pre={"pre":pre})
        edges += check_graph(mode["target"],groups,n+1)
        a = {j:(2*j+7)%P for j in range(1,13)}
        b = {j:(4*j+1)%P if n == 2 else pow(j,-1,P) for j in range(1,13)}
        c = a | {8:a[9],9:a[8]}
        edges += check_graph(mode["control"],dict(true={"A":a,"B":b},corrupt={"C":c}),n+1)
        assert not mode["control"]["true"]["witness"] and mode["control"]["corrupt"]["witness"]
    a = {j:(2*j+7)%P for j in range(1,13)}
    b = {j:(4*j+1)%P for j in range(1,13)}
    t = {j:j+13 for j in range(1,13)}
    q = t | {4:t[5],5:t[4]}
    control = extra["control"]["corrupt"]
    check_multiplier(control["witness"],{"A":a,"B":b,"T":t,"Q":q},control["direction"])
    stutter = dict(zip(rows["E1"][34:38],rows["W1"][34:38],strict=True))
    direct["stutter"] = stutter
    assert len(physical["counters"]) == 80
    core = {14}
    graph = [(x,y) for f in direct.values() for x,y in f.items()]
    while (expanded := core | {z for x,y in graph if x in core or y in core for z in (x,y)}) != core:
        core = expanded
    assert len(core) == 47 and core == set(physical["components"][0][1])
    control_edges = {name:[(a,b) for a,b in f.items() if a in core and b in core]
                     for name,f in (late | {"pre":pre}).items()}
    target_prediction = {}
    assert all(0 < counts[0] <= 82**3 and (counts[-1] == 1 or counts[0] == 82**3)
               for counts in physical["counters"])
    for item in physical["witnesses"]:
        chart = item["chart"]
        assert sorted(chart) == list(range(P)) and chart[14] == 0 and chart[51] == 1
        assert digest(bytes(chart)) == item["chart_sha256"]
        for name,f in direct.items():
            m,c = item["maps"][name]
            assert all((m*chart[x]+c)%P == chart[y] for x,y in f.items())
        decoded = [ratios(chart,rows[name][start:start+23]) for name,start in EARLY]
        assert all(d == decoded[0] for d in decoded)
        diff = [i+36 for i,(u,v) in enumerate(zip(ratios(chart,rows["E1"][34:50]),
                                                  ratios(chart,rows["W1"][34:50]),strict=True)) if u != v]
        assert diff == [38]
        assert all(len(pairs) >= 3 for pairs in control_edges.values())
        allowed = {name:accepts_affine(e, chart) for name,e in control_edges.items()}
        target_prediction[item["chart_sha256"]] = allowed
    assert len(target_prediction) == sum(x[-1] for x in physical["counters"]) == 39
    linear_checks = linear_oracle()
    payload = dict(status="PASS", graph_result_sha256=d0, multiplier_result_sha256=d1,
                   sample_result_sha256=d2, scan_result_sha256=d3,
                   audit_code_sha256=digest(Path(__file__).read_bytes()), graph_edge_counts=edges,
                   linear_oracle_shift_vectors=linear_checks, physical_keys=len(target_prediction),
                   evaluation_pinned_edges={k:len(v) for k,v in control_edges.items()},
                   evaluation=target_prediction)
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(edges,linear_checks,len(target_prediction),payload["evaluation_pinned_edges"],
          {name:sum(v[name] for v in target_prediction.values()) for name in control_edges})


if __name__ == "__main__":
    main()
