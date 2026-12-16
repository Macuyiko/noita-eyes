"""Optimize static homophone capacity within each fixed early placement."""

import json
import math
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

from run import CORPUS, HERE, INV, P, base_codes, profile, root, sha, structure, union

BUDGET = 30_000


@njit
def score(chart, triples, pairs, parent, sizes, codes):
    for i in range(1,P):
        parent[i] = i
        sizes[i] = 0
    for i,(a,b,c) in enumerate(triples):
        codes[i] = (chart[c]-chart[b])*INV[(chart[b]-chart[a])%P]%P
    for a,b in pairs:
        union(parent,codes[a],codes[b])
    count, largest = 0,0
    for i in range(1,P):
        g = root(parent,i)
        count += g == i
        sizes[g] += 1
        largest = max(largest,sizes[g])
    return count*20-largest


@njit(parallel=True)
def optimize(partials, baseline, triples, pairs):
    output = np.empty((len(partials),2,P),np.int32)
    values = np.empty((len(partials),2,3),np.int32)
    for i in prange(len(partials)):
        free = np.flatnonzero(partials[i] < 0)
        parent = np.zeros(P,np.int32)
        sizes = np.zeros(P,np.int32)
        codes = np.empty(len(triples),np.int32)
        for j in range(2):
            np.random.seed(115130+2*i+j)
            q = baseline[i].copy()
            if j == 1:
                q[free] = np.random.permutation(q[free])
            current = score(q,triples,pairs,parent,sizes,codes)
            values[i,j,0] = current
            best = current
            output[i,j,:] = q
            successes = 0
            for tick in range(BUDGET):
                a = np.random.randint(len(free))
                b = np.random.randint(len(free)-1)
                if b >= a:
                    b += 1
                x,y = free[a],free[b]
                q[x],q[y] = q[y],q[x]
                proposed = score(q,triples,pairs,parent,sizes,codes)
                change = proposed-current
                heat = 46.0 * (0.005 ** (tick/BUDGET))
                if change >= 0 or np.random.random() < math.exp(change/heat):
                    current = proposed
                    successes += 1
                    if current > best:
                        best = current
                        output[i,j,:] = q
                else:
                    q[x],q[y] = q[y],q[x]
            values[i,j,1:] = np.array([best,successes],np.int32)
    return output,values


def main():
    set_num_threads(16)
    frozen = (HERE/"result.json").read_bytes()
    original = json.loads(frozen)
    data = json.loads(CORPUS.read_bytes())
    rows = {x:data["full"][x] for x in data["names"]}
    triples,positions,breaks,edges = structure(rows)
    relevant = np.unique(edges["all"])
    indices = {v:i for i,v in enumerate(relevant)}
    ties = np.array([[indices[a],indices[b]] for a,b in edges["all"]],np.int32)
    charts,scores = optimize(np.array([x["chart"] for x in original["keys"]],np.int32),
                             np.array([x["best"]["chart"] for x in original["keys"]],np.int32),
                             triples[relevant],ties)
    records = []
    for cohort, results in zip(charts,scores,strict=True):
        row = []
        for q,data in zip(cohort,results,strict=True):
            stats = list(profile(base_codes(q,triples),edges["all"],-1,positions,breaks))
            assert 20*stats[0]-stats[3] == data[1]
            chart = q.tolist()
            row.append(dict(chart=chart,chart_sha256=sha(bytes(chart)),profile=stats,scores=data.tolist()))
        records.append(row)
    flat = [r for group in records for r in group]
    best = max(flat,key=lambda r:r["scores"][1])
    items = [r["profile"] for r in flat if r["profile"][0] >= 37]
    print("best",best["profile"],"at least 37",len(items),
          [min((r[j] for r in items),default=None) for j in range(1,4)],flush=True)
    output = dict(samples=records,proposals=BUDGET,source_sha256=sha(frozen),
                  hashes={p.name:sha(p.read_bytes()) for p in (Path(__file__),HERE/"SEARCH.md",HERE/"run.py")})
    (HERE/"search.json").write_text(json.dumps(output,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
