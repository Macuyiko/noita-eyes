"""Exhaust all affine early cores and test their fixed late correspondences."""

import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"relative_repeat_joint"
sys.path.insert(0, str(PRIOR))
from run import CORPUS, P, actual_groups
from scan import I, geometry, mark, solve, tree_fill


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@njit
def free_columns(matrix):
    pivots = np.full(3, -1, np.int32)
    for i in range(len(matrix)):
        for j in range(3):
            if matrix[i,j]:
                pivots[j] = i
                break
    return pivots


@njit
def core_fill(labels, coeff, shifts, q, occupied):
    occupied[:] = False
    for x in labels:
        r = (coeff[x,0]*shifts[0]+coeff[x,1]*shifts[1]+coeff[x,2]*shifts[2]) % P
        if occupied[r]:
            return False
        q[x] = r
        occupied[r] = True
    return True


@njit
def count_placements(q, used, slopes, inverse, shifts, s1, lab1, t1, s2, lab2, t2):
    first = np.empty((P,P),dtype=np.bool_)
    second = np.empty((P,P),dtype=np.bool_)
    n_first = n_second = 0
    for r in range(P):
        for seed, labels, tree, kept, n in ((s1,lab1,t1,first,n_first),(s2,lab2,t2,second,n_second)):
            tree_fill(q,tree,seed,r,slopes,inverse,shifts)
            kept[n] = used
            if mark(q,labels,kept[n]):
                if seed == s1:
                    n_first += 1
                else:
                    n_second += 1
    total = 0
    # The two occupancy rows include the primary core. Only overlap outside
    # that core invalidates a pair of placements.
    for i in range(n_first):
        for j in range(n_second):
            okay = True
            for r in range(P):
                if first[i,r] and second[j,r] and not used[r]:
                    okay = False
                    break
            total += okay
    return total


@njit
def affine_possible(q, edges):
    x,y = edges[0]
    a,b = edges[1]
    m = (q[b]-q[y])*I[(q[a]-q[x]) % P] % P
    t = (q[y]-m*q[x]) % P
    for a,b in edges[2:]:
        if (m*q[a]+t) % P != q[b]:
            return False
    return True


@njit(parallel=True)
def census(tree, extra, labels, s1, lab1, t1, s2, lab2, t2, late, boundaries):
    counts = np.zeros((80,7),np.int64)
    saved = np.empty((80,1024,12),np.int32)
    for index in prange(80):
        coeff = np.zeros((P,3),np.int32)
        matrix = np.zeros((len(extra)+1,4),np.int32)
        shifts = np.zeros(4,np.int32)
        slopes = np.array([0,0,0,index+2],np.int32)
        inverse = np.array([0,0,0,I[index+2]],np.int32)
        q = np.full(P,-1,np.int32)
        occupied = np.empty(P,np.bool_)
        for m1 in range(1,P):
            slopes[0], inverse[0] = m1,I[m1]
            for m2 in range(1,P):
                slopes[1], inverse[1] = m2,I[m2]
                for m3 in range(1,P):
                    slopes[2], inverse[2] = m3,I[m3]
                    counts[index,0] += 1
                    for a,b,k,d in tree:
                        m = slopes[k] if d == 1 else inverse[k]
                        s = 1 if d == 1 else -m
                        for j in range(3):
                            coeff[b,j] = (m*coeff[a,j]+(s if k == j else 0)) % P
                    for i,(a,b,k) in enumerate(extra):
                        for j in range(3):
                            matrix[i,j] = (coeff[a,j]*slopes[k]+(1 if k == j else 0)-coeff[b,j]) % P
                        matrix[i,3] = 0
                    matrix[len(extra),:3] = coeff[51]
                    matrix[len(extra),3] = 1
                    status = solve(matrix,len(matrix),shifts)
                    counts[index,1+status] += 1
                    if status == 0:
                        continue
                    pivot = free_columns(matrix) if status == 1 else np.array([0,1,2],np.int32)
                    free = np.count_nonzero(pivot == -1)
                    total = P**free
                    for code in range(total):
                        if status == 1:
                            remaining = code
                            for j in range(3):
                                if pivot[j] == -1:
                                    shifts[j] = remaining % P
                                    remaining //= P
                            for j in range(2,-1,-1):
                                row = pivot[j]
                                if row != -1:
                                    v = matrix[row,3]
                                    for k in range(j+1,3):
                                        v -= matrix[row,k]*shifts[k]
                                    shifts[j] = v % P
                        counts[index,4] += 1
                        if not core_fill(labels,coeff,shifts,q,occupied):
                            continue
                        seq = counts[index,5]
                        counts[index,5] += 1
                        room = count_placements(q,occupied,slopes,inverse,shifts,s1,lab1,t1,s2,lab2,t2)
                        counts[index,6] += room > 0
                        if seq < saved.shape[1]:
                            saved[index,seq,:4] = slopes
                            saved[index,seq,4:7] = shifts[:3]
                            saved[index,seq,7] = room
                            for j in range(len(boundaries)-1):
                                saved[index,seq,8+j] = affine_possible(q,late[boundaries[j]:boundaries[j+1]])
    return counts,saved


def setup(rows):
    groups = actual_groups(rows,2)
    early = {name: f for name,f in groups["early"].items() if name.startswith("W134-")} | groups["stutter"]
    comps = geometry(early.values())
    anchor = set(comps[0][1])
    pairs = {name:[(a,b) for a,b in f.items() if a in anchor and b in anchor]
             for name,f in (groups["late"] | groups["pre"]).items()}
    return early,comps,pairs


def main():
    set_num_threads(16)
    data = json.loads(CORPUS.read_bytes())
    rows = data["full"]
    assert sum(len(rows[x]) for x in data["names"]) == 1036
    early,comps,pairs = setup(rows)
    (s0,l0,t0,e0),(s1,l1,t1,e1),(s2,l2,t2,e2) = comps
    assert s0 == 14 and 51 in l0 and len(l0) == 47 and not e1 and not e2
    arr = lambda x: np.array(x,dtype=np.int32)
    counts, stored = census(arr(t0),arr(e0),arr(l0),s1,arr(l1),arr(t1),s2,arr(l2),arr(t2),
                            arr([e for p in pairs.values() for e in p]),
                            arr([0,*np.cumsum(list(map(len,pairs.values())))]))
    assert np.all(counts[:,0] == 82**3)
    assert np.all(counts[:,5] <= stored.shape[1])
    keys = [v.tolist() for i,c in enumerate(counts) for v in stored[i,:c[5]]]
    print(counts.sum(axis=0).tolist(),len(keys),[sum(k[i] for k in keys) for i in range(8,12)],flush=True)
    result = dict(records=keys,counters=counts.tolist(),late=list(pairs),pinned=pairs,primary=sorted(l0),
                  hashes={str(p.relative_to(ROOT)):digest(p) for p in
                          (CORPUS,Path(__file__),HERE/"PLAN.md",PRIOR/"run.py",PRIOR/"scan.py",PRIOR/"scan.json")})
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
