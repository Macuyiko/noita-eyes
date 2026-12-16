"""Search N1151 rank completions directly for lower repetition."""

import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.ratio_late_homophones.run import CORPUS, INV, P, root, structure, union

PRIOR = HERE.parent/"ratio_late_homophones"
BUDGET = 20_000
MINIMUM = 37


def sha(data):
    return hashlib.sha256(data).hexdigest()


@njit
def stats(q, triples, positions, breaks, edges, weights, mapping, counts, codes):
    counts[:] = 0
    for r in range(1,P):
        mapping[r] = r
    for i,(a,b,c) in enumerate(triples):
        codes[i] = (q[c]-q[b])*INV[(q[b]-q[a])%P]%P
    for a,b in edges:
        union(mapping,codes[a],codes[b])
    for i in range(1,P):
        mapping[i] = root(mapping,i)
    largest = 0
    for i,c in enumerate(codes):
        component = mapping[c]
        counts[component] += weights[i]
        largest = max(largest,counts[component])
    observed = int(np.count_nonzero(counts))
    longest = 0
    for j in range(len(breaks)-1):
        run, previous = 0,-1
        for t in range(breaks[j],breaks[j+1]):
            current = mapping[codes[positions[t]]]
            run = run+1 if current == previous else 1
            longest = max(longest,run)
            previous = current
    return observed,largest,longest


@njit
def priority(metrics, focus):
    observed,largest,run = metrics
    shape = (largest,run) if focus == 0 else (run,largest)
    return shape[0],shape[1],-observed


@njit
def cost(metrics, focus):
    observed,largest,run = metrics
    shape = 10*largest+2*run if focus == 0 else largest+65*run
    return shape+1100*max(0,MINIMUM-observed)


@njit(parallel=True)
def anneal(partials, initial, triples, positions, breaks, edges, weights):
    out = np.full((len(partials),2,P),-1,np.int32)
    capture = np.full((len(partials),2,7),-1,np.int32)
    for at in prange(2*len(partials)):
        i,focus = at//2,at%2
        np.random.seed(115200+at)
        q = initial[i,focus].copy()
        free = np.flatnonzero(partials[i] < 0)
        mapping = np.zeros(P,np.int32)
        counts = np.zeros(P,np.int32)
        codes = np.empty(len(triples),np.int32)
        current = stats(q,triples,positions,breaks,edges,weights,mapping,counts,codes)
        energy = cost(current,focus)
        for k in range(3):
            capture[i,focus,k] = current[k]
        best = current
        best_valid = current[0] >= MINIMUM
        if best_valid:
            out[i,focus] = q
        accepted = 0
        for step in range(BUDGET):
            a = np.random.randint(len(free))
            b = (a+np.random.randint(1,len(free)))%len(free)
            x,y = free[a],free[b]
            q[x],q[y] = q[y],q[x]
            candidate = stats(q,triples,positions,breaks,edges,weights,mapping,counts,codes)
            score = cost(candidate,focus)
            heat = 270.0*(0.004**(step/BUDGET))
            if score <= energy or np.random.random() < math.exp((energy-score)/heat):
                energy = score
                accepted += 1
                if candidate[0] >= MINIMUM and (not best_valid or priority(candidate,focus) < priority(best,focus)):
                    best_valid = True
                    best = candidate
                    out[i,focus] = q
            else:
                q[x],q[y] = q[y],q[x]
        if best_valid:
            for k in range(3):
                capture[i,focus,k+3] = best[k]
        capture[i,focus,6] = accepted
    return out,capture


def main():
    set_num_threads(16)
    data = json.loads(CORPUS.read_bytes())
    rows = {n:data["full"][n] for n in data["names"]}
    assert sum(map(len,rows.values())) == 1036
    first = json.loads((PRIOR/"result.json").read_bytes())
    second = json.loads((PRIOR/"search.json").read_bytes())
    assert len(first["keys"]) == len(second["samples"]) == 144
    assert sha((PRIOR/"result.json").read_bytes()) == second["source_sha256"]
    triples,positions,breaks,edges = structure(rows)
    out,notes = anneal(np.array([r["chart"] for r in first["keys"]],np.int32),
                       np.array([[r["chart"] for r in cohort] for cohort in second["samples"]],np.int32),
                       triples,positions,breaks,edges["all"],np.bincount(positions))
    result = []
    for chart_group,note_group in zip(out,notes,strict=True):
        pair = []
        for q,rec in zip(chart_group,note_group,strict=True):
            feasible = rec[3] >= MINIMUM
            chart = q.tolist() if feasible else None
            pair.append(dict(chart=chart,chart_sha256=sha(bytes(chart)) if chart else None,trace=rec.tolist()))
        result.append(pair)
    for j in range(2):
        values = [group[j]["trace"][3:6] for group in result if group[j]["chart"]]
        print(j,len(values),min(values,key=lambda r:(r[1+j],r[2-j],-r[0])),flush=True)
    paths = (CORPUS,Path(__file__),HERE/"PLAN.md",PRIOR/"result.json",PRIOR/"search.json",PRIOR/"run.py")
    receipt = dict(results=result,minimum=MINIMUM,proposals=BUDGET,
                   hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
