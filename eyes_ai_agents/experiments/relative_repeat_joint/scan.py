"""Exhaustively scan scalar affine slopes for the early joint constraints."""

import json
from collections import deque
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

from run import CORPUS, HERE, P, actual_groups, sha

I = np.array([0]+[pow(x,-1,P) for x in range(1,P)], dtype=np.int32)


def geometry(maps):
    adjacency = [[] for _ in range(P)]
    edges = []
    for j, f in enumerate(maps):
        for a, b in f.items():
            edges.append((a,b,j))
            adjacency[a].append((b,j,1))
            adjacency[b].append((a,j,-1))
    seen = set()
    comps = []
    for seed in [14, *[k for k in range(P) if k != 14 and adjacency[k]]]:
        if seed in seen:
            continue
        seen.add(seed)
        tree = []
        bfs = deque([seed])
        labs = [seed]
        redundant = []
        used = set()
        while bfs:
            a = bfs.popleft()
            for b, j, d in adjacency[a]:
                if b not in seen:
                    tree.append((a,b,j,d))
                    used.add((a,b,j) if d == 1 else (b,a,j))
                    labs.append(b)
                    seen.add(b)
                    bfs.append(b)
        redundant = [e for e in edges if e[0] in labs and e not in used]
        comps.append((seed, labs, tree, redundant))
    return comps


@njit
def solve(M, height, ranks):
    pivot = 0
    for x in range(3):
        row = pivot
        while row < height and M[row,x] == 0:
            row += 1
        if row == height:
            continue
        for j in range(x,4):
            M[row,j], M[pivot,j] = M[pivot,j], M[row,j]
        inv = I[M[pivot,x]]
        for j in range(x,4):
            M[pivot,j] = M[pivot,j]*inv % P
        for i in range(height):
            if i != pivot and M[i,x]:
                u = M[i,x]
                for j in range(x,4):
                    M[i,j] = (M[i,j]-u*M[pivot,j]) % P
        pivot += 1
    for row in range(pivot,height):
        if M[row,3]:
            return 0
    if pivot < 3:
        return 1
    for j in range(3):
        ranks[j] = M[j,3]
    return 2


@njit
def tree_fill(q, tree, seed, value, slopes, inverse, shifts):
    q[seed] = value
    for a,b,k,d in tree:
        if d > 0:
            q[b] = (q[a]*slopes[k]+shifts[k]) % P
        else:
            q[b] = (q[a]-shifts[k])*inverse[k] % P


@njit
def mark(q, labels, used):
    for x in labels:
        val = q[x]
        if used[val]:
            return False
        used[val] = True
    return True


@njit(parallel=True)
def census(tree, extra, first, s1, lab1, t1, s2, lab2, t2):
    counters = np.zeros((80,5), dtype=np.int64)
    actual = np.full((80,P),-1,dtype=np.int16)
    retained = np.full((80,7),-1,dtype=np.int16)
    for index in prange(80):
        coeff = np.zeros((P,3), dtype=np.int32)
        mat = np.zeros((len(extra)+1,4), dtype=np.int32)
        q = np.full(P,-1,dtype=np.int16)
        used = np.empty(P,dtype=np.bool_)
        second = np.empty(P,dtype=np.bool_)
        third = np.empty(P,dtype=np.bool_)
        slopes = np.array([0,0,0,index+2], dtype=np.int32)
        inverse = np.array([0,0,0,I[index+2]], dtype=np.int32)
        shifts = np.zeros(4, dtype=np.int32)
        for m1 in range(1,P):
            slopes[0], inverse[0] = m1, I[m1]
            for m2 in range(1,P):
                slopes[1], inverse[1] = m2, I[m2]
                for m3 in range(1,P):
                    slopes[2], inverse[2] = m3, I[m3]
                    counters[index,0] += 1
                    for a,b,k,d in tree:
                        m = slopes[k] if d > 0 else inverse[k]
                        shift = 1 if d > 0 else -m
                        for j in range(3):
                            coeff[b,j] = (m*coeff[a,j] + (shift if k == j else 0)) % P
                    for row,(a,b,k) in enumerate(extra):
                        for j in range(3):
                            mat[row,j] = (slopes[k]*coeff[a,j]+(1 if k == j else 0)-coeff[b,j]) % P
                        mat[row,3] = 0
                    for j in range(3):
                        mat[len(extra),j] = coeff[51,j]
                    mat[len(extra),3] = 1
                    status = solve(mat,len(mat),shifts)
                    if status < 2:
                        counters[index,1+status] += 1
                        continue
                    used[:] = False
                    for x in first:
                        q[x] = (coeff[x,0]*shifts[0]+coeff[x,1]*shifts[1]+coeff[x,2]*shifts[2]) % P
                    if not mark(q,first,used):
                        continue
                    counters[index,3] += 1
                    for u in range(P):
                        tree_fill(q,t1,s1,u,slopes,inverse,shifts)
                        second[:] = used
                        if not mark(q,lab1,second):
                            continue
                        for v in range(P):
                            tree_fill(q,t2,s2,v,slopes,inverse,shifts)
                            third[:] = second
                            if mark(q,lab2,third):
                                counters[index,4] += 1
                                actual[index] = q
                                for j in range(4):
                                    retained[index,j] = slopes[j]
                                for j in range(3):
                                    retained[index,j+4] = shifts[j]
                                break
                        if counters[index,4]:
                            break
                    if counters[index,4]:
                        break
                if counters[index,4]:
                    break
            if counters[index,4]:
                break
    return counters, actual, retained


def main():
    set_num_threads(16)
    raw = json.loads(CORPUS.read_bytes())["full"]
    family = actual_groups(raw, 2)
    basis = {k: v for k,v in family["early"].items() if k.startswith("W134-")}
    basis.update(family["stutter"])
    comps = geometry(basis.values())
    print("components",[(s,len(l),len(t),len(e)) for s,l,t,e in comps],flush=True)
    arr = lambda x: np.array(x,dtype=np.int32)
    (s,lab,t,e),(s1,lab1,t1,e1),(s2,lab2,t2,e2) = comps
    assert s == 14 and 51 in lab and not e1 and not e2
    count, charts, found = census(arr(t),arr(e),arr(lab),s1,arr(lab1),arr(t1),s2,arr(lab2),arr(t2))
    print("total",count.sum(axis=0).tolist(),flush=True)
    witnesses = []
    for chart, values in zip(charts,found,strict=True):
        if values[0] < 0:
            continue
        q = chart.tolist()
        other = iter(sorted(set(range(P))-set(q)))
        q = [x if x >= 0 else next(other) for x in q]
        a,b = values[:4].tolist(), values[4:].tolist()+[0]
        assert sorted(q) == list(range(P)) and q[14] == 0 and q[51] == 1
        for f,m,k in zip(basis.values(),a,b,strict=True):
            assert all((m*q[u]+k)%P == q[v] for u,v in f.items())
        witnesses.append(dict(chart=q, chart_sha256=__import__("hashlib").sha256(bytes(q)).hexdigest(),
                              maps={name:[m,k] for name,m,k in zip(basis,a,b,strict=True)}))
    payload = dict(counters=count.tolist(),witnesses=witnesses,components=comps,
                   hashes={p.name:sha(p) for p in (Path(__file__),HERE/"run.py",CORPUS,HERE/"SCAN_PLAN.md")})
    (HERE/"scan.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
