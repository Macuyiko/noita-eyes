"""Bound static meaning capacity over all N1150 partial rank charts."""

import hashlib
import json
import random
from collections import deque
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
PREVIOUS = HERE.parent/"relative_joint_exhaustive/result.json"
P = 83
INV = np.array([0]+[pow(k,-1,P) for k in range(1,P)])
EARLY = [("W1",34),("W1",64),("E2",39),("E2",74)]
POLICIES = ("stutter","pre","triangle","all")
SAMPLES = 32


def sha(data):
    return hashlib.sha256(data).hexdigest()


def early_edges(rows):
    sources = [rows[a][s:s+23] for a,s in EARLY]
    pairs = [set(zip(sources[0],r,strict=True)) for r in sources[1:]]
    pairs.append(set(zip(rows["E1"][34:38],rows["W1"][34:38],strict=True)))
    return [(x,y,i) for i,f in enumerate(pairs) for x,y in sorted(f)]


def propagate(edges, state, a, b):
    adj = [[] for _ in range(P)]
    for u,v,i in edges:
        adj[u].append((v,a[i],b[i]))
        inv = pow(a[i],-1,P)
        adj[v].append((u,inv,-b[i]*inv))
    queue = deque(state)
    chart = state.copy()
    while queue:
        u = queue.popleft()
        for v,m,t in adj[u]:
            value = (m*chart[u]+t)%P
            if v in chart:
                assert chart[v] == value
            else:
                chart[v] = value
                queue.append(v)
    return chart


def assignments(rows, prior):
    edges = early_edges(rows)
    all_keys = []
    for i, record in enumerate(prior["records"]):
        slopes, shifts, count = record[:4],record[4:7]+[0],record[7]
        base = propagate(edges,{14:0,51:1},slopes,shifts)
        left, right = [
            [propagate(edges,{seed:r},slopes,shifts) for r in range(P) if r not in base.values()]
            for seed in (3,11)
        ]
        seen = 0
        for a in left:
            for b in right:
                q = base | a | b
                if len(set(q.values())) == len(q) == 58:
                    seen += 1
                    partial = [q.get(x,-1) for x in range(P)]
                    all_keys.append(dict(prior_index=i,chart=partial))
        assert seen == count
    assert len(all_keys) == len({tuple(r["chart"]) for r in all_keys}) == 144
    return all_keys


def tie_sets():
    early = [(("E1",38),("W1",38))]
    pre = [(("W4",i),("E5",i-1)) for i in range(36,67)]
    triangle = [(("E4",i),(p,i+delta)) for p,delta in (("W4",3),("E5",1)) for i in range(70,98)]
    return dict(stutter=early,pre=early+pre,triangle=early+triangle,all=early+pre+triangle)


@njit
def base_codes(q, triples):
    out = np.full(len(triples),-1,np.int32)
    for i,(a,b,c) in enumerate(triples):
        if a == c:
            out[i] = 82
        elif q[a] >= 0 and q[b] >= 0 and q[c] >= 0:
            out[i] = (q[c]-q[b])*INV[(q[b]-q[a])%P]%P
    return out


@njit
def root(parent,x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


@njit
def union(parent,x,y):
    a,b = root(parent,x),root(parent,y)
    if a != b:
        parent[max(a,b)] = min(a,b)


@njit
def profile(codes, pairs, omit, positions, breaks):
    parent = np.arange(P+len(codes),dtype=np.int32)
    for i,code in enumerate(codes):
        if code > 0:
            union(parent,code,P+i)
    for i,(a,b) in enumerate(pairs):
        if i != omit:
            union(parent,P+a,P+b)
    histogram = np.zeros(len(parent),np.int32)
    capacity = 0
    for i in range(1,P):
        capacity += root(parent,i) == i
    longest = 0
    for k in range(len(breaks)-1):
        previous, run = -1,0
        for i in range(breaks[k],breaks[k+1]):
            component = root(parent,P+positions[i])
            histogram[component] += 1
            run = run+1 if component == previous else 1
            longest = max(longest,run)
            previous = component
    max_codes = np.zeros(P,np.int32)
    for i in range(1,P):
        max_codes[root(parent,i)] += 1
    return capacity,longest,histogram.max(),max_codes.max()


def structure(rows):
    locations = {}
    unique = {}
    breaks = [0]
    for p,row in rows.items():
        for i in range(4,len(row)):
            triple = tuple(row[i-2:i+1])
            locations[p,i] = unique.setdefault(triple,len(unique))
        breaks.append(len(locations))
    edges = {k:np.array([(locations[a],locations[b]) for a,b in ties],np.int32)
             for k,ties in tie_sets().items()}
    return np.array(list(unique),np.int32),np.array(list(locations.values()),np.int32),np.array(breaks,np.int32),edges


def main():
    raw = json.loads(CORPUS.read_bytes())
    rows = {x:raw["full"][x] for x in raw["names"]}
    assert sum(map(len,rows.values())) == 1036
    prior = json.loads(PREVIOUS.read_bytes())
    triples, positions, breaks, edges = structure(rows)
    output = []
    for i, item in enumerate(assignments(rows,prior)):
        q = np.array(item["chart"],np.int32)
        codes = base_codes(q,triples)
        partial = {k:list(profile(codes,p,-1,positions,breaks)) for k,p in edges.items()}
        omitted = [list(profile(codes,edges["all"],j,positions,breaks)) for j in range(1,len(edges["all"]))]
        free = sorted(set(range(P))-set(q.tolist()))
        rng = random.Random(115100+i)
        best = None
        all_sample = []
        for _ in range(SAMPLES):
            completion = q.copy()
            completion[q < 0] = rng.sample(free,len(free))
            result = list(profile(base_codes(completion,triples),edges["all"],-1,positions,breaks))
            assert result[0] <= partial["all"][0]
            assert all(x >= y for x,y in zip(result[1:],partial["all"][1:],strict=True))
            key = (result[0],-result[3],-result[1],-result[2])
            if best is None or key > best[0]:
                frozen = completion.tolist()
                best = (key,dict(profile=result,chart=frozen,sha256=sha(bytes(frozen))))
            all_sample.append(result)
        item.update(partial=partial,omitted=omitted,best=best[1],sample=all_sample)
        output.append(item)
    print(len(output),{k:[min(i["partial"][k][0] for i in output),max(i["partial"][k][0] for i in output)]
                       for k in edges},flush=True)
    print("partial maxima",max(x[0] for i in output for x in i["omitted"]),
          "partial minima",[min(i["partial"]["all"][j] for i in output) for j in range(1,4)],
          "best sample",max((i["best"]["profile"] for i in output),key=lambda x:(x[0],-x[3],-x[1],-x[2])),flush=True)
    paths = (CORPUS,PREVIOUS,HERE/"PLAN.md",Path(__file__))
    receipt = dict(keys=output,ties=tie_sets(),n_triples=len(triples),n_positions=len(positions),
                   hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
