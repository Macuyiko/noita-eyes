"""Independently enumerate all slope systems from four anchored ranks."""

import hashlib
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
MULT_INV = np.array([0]+[pow(k,P-2,P) for k in range(1,P)],np.int32)
EARLY = (("W1",34),("W1",64),("E2",39),("E2",74))
LATE = (("E4",68),("W4",71),("E5",69))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def family(rows):
    begin = rows["W1"][34:57]
    early = [set(zip(begin,rows[a][t:t+23],strict=True)) for a,t in EARLY[1:]]
    early.append(set(zip(rows["E1"][34:38],rows["W1"][34:38],strict=True)))
    late = {f"{a}{s}-{b}{t}": set(zip(rows[a][s:s+30],rows[b][t:t+30],strict=True))
            for (a,s),(b,t) in combinations(LATE,2)}
    late["pre"] = set(zip(rows["W4"][34:67],rows["E5"][33:66],strict=True))
    return early,late


def forest(maps):
    all_edges = {(u,v,j) for j,f in enumerate(maps) for u,v in f}
    roots = {14,51,26,20}
    pending = roots.copy()
    arcs = []
    walked = set()
    while pending:
        a = pending.pop()
        for u,v,k in sorted(all_edges,reverse=True):
            if u == a and v not in walked | pending | roots:
                arcs.append((a,v,k,False))
                pending.add(v)
            elif v == a and u not in walked | pending | roots:
                arcs.append((a,u,k,True))
                pending.add(u)
        walked.add(a)
    tree = {(v,u,k) if rev else (u,v,k) for u,v,k,rev in arcs}
    extras = sorted((u,v,k) for u,v,k in all_edges-tree if u in walked)
    return np.array(arcs,np.int32),np.array(extras,np.int32),np.array(sorted(walked),np.int32)


@njit
def diagonalize(mat, pivots):
    pivots[:] = -1
    rank = 0
    for col in (2,1,0):
        i = rank
        while i < len(mat) and not mat[i,col]:
            i += 1
        if i == len(mat):
            continue
        fac = MULT_INV[mat[i,col]]
        for k in range(4):
            value = mat[i,k]*fac % P
            mat[i,k] = mat[rank,k]
            mat[rank,k] = value
        for h in range(len(mat)):
            if h != rank:
                z = mat[h,col]
                for k in range(4):
                    mat[h,k] = (mat[h,k]-z*mat[rank,k]) % P
        pivots[col] = rank
        rank += 1
    for k in range(rank,len(mat)):
        if mat[k,3]:
            return -1
    return rank


@njit(parallel=True)
def independent(arcs, equations, labels):
    # Count all shift assignments and store every distinct injective rank system.
    numbers = np.zeros((80,5),np.int64)
    keys = np.empty((80,1024,7),np.int32)
    for i in prange(80):
        forward = np.empty(4,np.int32)
        reverse = np.empty_like(forward)
        forward[3], reverse[3] = i+2, MULT_INV[i+2]
        data = np.zeros((P,4),np.int32)
        data[51,3] = 1
        data[26,3] = i+2
        data[20,3] = (i+2)**2 % P
        matrix = np.zeros((len(equations),4),np.int32)
        pivots = np.empty(3,np.int32)
        shifts = np.empty(3,np.int32)
        seen = np.empty(P,np.bool_)
        for a in range(1,P):
            forward[0],reverse[0] = a,MULT_INV[a]
            for b in range(1,P):
                forward[1],reverse[1] = b,MULT_INV[b]
                for c in range(1,P):
                    forward[2],reverse[2] = c,MULT_INV[c]
                    for u,v,j,rev in arcs:
                        rate = reverse[j] if rev else forward[j]
                        for k in range(4):
                            data[v,k] = (data[u,k]*rate+(0 if j != k or k == 3 else -rate if rev else 1))%P
                    for r,(u,v,j) in enumerate(equations):
                        for k in range(3):
                            matrix[r,k] = (data[v,k]-forward[j]*data[u,k]-(j == k))%P
                        matrix[r,3] = (forward[j]*data[u,3]-data[v,3])%P
                    rank = diagonalize(matrix,pivots)
                    if rank == -1:
                        numbers[i,0] += 1
                        continue
                    numbers[i,1 if rank < 3 else 2] += 1
                    for trial in range(P**(3-rank)):
                        code = trial
                        for k in range(3):
                            if pivots[k] < 0:
                                shifts[k] = code%P
                                code //= P
                        for k in range(3):
                            if pivots[k] >= 0:
                                row = pivots[k]
                                value = matrix[row,3]
                                for j in range(3):
                                    if pivots[j] < 0:
                                        value -= matrix[row,j]*shifts[j]
                                shifts[k] = value%P
                        numbers[i,3] += 1
                        seen[:] = False
                        injective = True
                        for label in labels:
                            r = (data[label,3]+data[label,0]*shifts[0]+data[label,1]*shifts[1]+data[label,2]*shifts[2])%P
                            if seen[r]:
                                injective = False
                                break
                            seen[r] = True
                        if injective:
                            pos = numbers[i,4]
                            numbers[i,4] += 1
                            if pos < keys.shape[1]:
                                keys[i,pos,:4] = forward
                                keys[i,pos,4:] = shifts
    return numbers,keys


def push(edges, q, slope, shift):
    chart = dict(q)
    changed = True
    while changed:
        changed = False
        for u,v,j in edges:
            m,b = slope[j],shift[j]
            if u in chart:
                t = (m*chart[u]+b)%P
                if v in chart:
                    assert chart[v] == t
                else:
                    chart[v] = t
                    changed = True
            elif v in chart:
                chart[u] = (chart[v]-b)*pow(m,P-2,P)%P
                changed = True
    return chart


def verifies_late(chart, edges):
    (u,v),(a,b),*rest = sorted(edges)
    # Compare cross-products with the slope determined from the two base edges.
    run,rise = chart[a]-chart[u],chart[b]-chart[v]
    return all(((chart[x]-chart[u])*rise-(chart[y]-chart[v])*run)%P == 0 for x,y in rest)


def chart_hash(q):
    return sha(bytes(v for k in sorted(q) for v in (k,q[k])))


def calibrate(core):
    # Shift and affine maps on its numeric positions, then deliberately swap
    # two distinct targets while preserving the one-to-one property.
    rank_to_eye = {v:k for k,v in core.items()}
    n = 0
    for m,b in ((1,1),(2,3),(7,9)):
        relation = [(u,rank_to_eye[(m*v+b)%P]) for u,v in core.items() if (m*v+b)%P in rank_to_eye]
        assert len(relation) > 3 and verifies_late(core,relation)
        (u,y),(v,z),*rest = relation
        assert not verifies_late(core,[(u,z),(v,y),*rest])
        n += 2
    return n


def main():
    set_num_threads(16)
    payload = (HERE/"result.json").read_bytes()
    report = json.loads(payload)
    for path, digest in report["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == digest
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    early,late = family(corpus["full"])
    arcs,equations,labels = forest(early)
    assert labels.tolist() == report["primary"] and len(labels) == 47
    counts,keys = independent(arcs,equations,labels)
    stored = np.array(report["counters"],np.int64)
    assert np.array_equal(counts,stored[:,1:6])
    literal = {tuple(v) for i,n in enumerate(counts[:,4]) for v in keys[i,:n]}
    assert len(literal) == len(report["records"]) == counts[:,4].sum()
    assert literal == {tuple(r[:7]) for r in report["records"]}
    core_set = set(labels.tolist())
    projected = {k:set((a,b) for a,b in pairs if a in core_set and b in core_set) for k,pairs in late.items()}
    assert projected == {k:set(map(tuple,v)) for k,v in report["pinned"].items()}
    full_edges = sorted((u,v,j) for j,edges in enumerate(early) for u,v in edges)
    output = []
    controls = 0
    for *values, count, l1,l2,l3,l4 in report["records"]:
        a,b = values[:4],values[4:]+[0]
        core = push(full_edges,{14:0,51:1},a,b)
        assert set(core) == core_set and len(set(core.values())) == 47
        assert all((a[j]*core[u]+b[j])%P == core[v] for u,v,j in full_edges if u in core)
        assert [int(verifies_late(core,projected[key])) for key in report["late"]] == [l1,l2,l3,l4]
        used = set(core.values())
        pools = []
        for seed in (3,11):
            local = []
            for r in sorted(set(range(P))-used):
                small = push(full_edges,{seed:r},a,b)
                values_used = set(small.values())
                if len(small) == len(values_used) and not used & values_used:
                    local.append(values_used)
            pools.append(local)
        assert count == sum(not a&b for a in pools[0] for b in pools[1])
        controls += calibrate(core)
        output.append(dict(affine=values,core_sha256=chart_hash(core),placements=count))
    prior = json.loads((HERE.parent/"relative_repeat_joint/scan.json").read_bytes())
    # The ordered dictionaries of N1149 assign the first three maps, then S.
    for w in prior["witnesses"]:
        params = list(w["maps"].values())
        key = tuple(v[0] for v in params)+tuple(v[1] for v in params[:3])
        assert key in literal
        q = push(full_edges,{14:0,51:1},key[:4],(*key[4:],0))
        assert all(w["chart"][u] == r for u,r in q.items())
    receipt = dict(status="PASS",result_sha256=sha(payload),code_sha256=sha(Path(__file__).read_bytes()),
                   totals=stored.sum(axis=0).tolist(),late_survivors=[sum(r[i] for r in report["records"]) for i in range(8,12)],
                   prior_recovered=len(prior["witnesses"]),comparison_controls=controls,cores=output)
    (HERE/"audit.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")
    print(receipt["totals"],receipt["late_survivors"],controls,len({r["core_sha256"] for r in output}),
          sum(r["placements"] for r in output),flush=True)


if __name__ == "__main__":
    main()
