"""Independently enumerate by affine output multiplier and first head."""

import hashlib
import json
from pathlib import Path
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
BACK = np.array([0]+[pow(x,P-2,P) for x in range(1,P)],np.int32)


@njit(inline="always")
def ordinal(row,n,w,g,origin,s,u,v):
    inv = BACK[g]
    i = 0
    while i < n:
        h = ((row[i]-origin+P)*inv)%P
        if h >= w:
            break
        if h == 0:
            origin = (origin+g*v)%P
            g = g*u%P
            inv = BACK[g]
        else:
            origin = (origin+g*s)%P
        i += 1
    return i


@njit(parallel=True)
def scan(rows,lengths,width,all_panels):
    deepest = np.zeros((P,P-1,P),np.int16)
    first_ok = np.zeros_like(deepest)
    common = np.zeros_like(deepest)
    full_ok = np.zeros_like(deepest)
    for d in prange(P*(P-1)):
        s,u = d//(P-1),d%(P-1)+1
        for v in range(P):
            best,first,joint,complete = 0,0,0,0
            for g in range(1,P):
                for h in range(width):
                    origin = (rows[0,0]-g*h)%P
                    end = ordinal(rows[0],lengths[0],width,g,origin,s,u,v)
                    best = max(best,end)
                    if end == lengths[0]:
                        first += 1
                        if all_panels:
                            walked = end
                            for p in range(1,len(rows)):
                                depth = ordinal(rows[p],lengths[p],width,g,origin,s,u,v)
                                walked += depth
                                if depth != lengths[p]:
                                    break
                            joint = max(joint,walked)
                            complete += walked == lengths.sum()
            deepest[s,u-1,v] = best
            first_ok[s,u-1,v] = first
            common[s,u-1,v] = joint
            full_ok[s,u-1,v] = complete
    return deepest,first_ok,common,full_ok


def literal(initial,row,s,u,v,k):
    history = []
    order = initial[:]
    for c in row:
        loc = order.index(c)
        if loc >= k:
            break
        history.append(loc)
        if loc:
            order = order[s:]+order[:s]
        else:
            order = [order[(j*u+v)%P] for j in range(P)]
    return history


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def matrix(rows):
    lengths = np.array(list(map(len,rows)),dtype=np.int32)
    out = np.full((len(rows),max(lengths)),-1,np.int32)
    for i,row in enumerate(rows):
        out[i,:len(row)] = row
    return out,lengths


def initial(chart):
    a,b = chart
    return [(i-b)*pow(a,P-2,P)%P for i in range(P)]


def survivors(rows,counts,width,prior):
    for idx in np.argwhere(counts):
        s,i,v = map(int,idx)
        u = i+1
        found = 0
        for m in range(1,P):
            for head in range(width):
                start = (rows[0][0]-m*head)%P
                order = [(m*x+start)%P for x in range(P)]
                if all(len(literal(order,row,s,u,v,width)) == len(row) for row in rows):
                    a = pow(m,P-2,P)
                    assert len(set(order)) == P
                    found += 1
                    prior.append(dict(rule=[s,u,v],chart=[a,-a*start%P]))
        assert found == counts[s,i,v]


def main():
    set_num_threads(16)
    payload = (HERE/"result.json").read_bytes()
    result = json.loads(payload)
    for path,digest in result["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == digest
    data = json.loads((ROOT/"data/corpus.json").read_bytes())
    assert sum(len(data["full"][n]) for n in data["names"]) == 1036
    stored = np.load(HERE/"sweep.npz")
    checked = 0
    replayed = 0
    for name,record in result["entries"].items():
        if name.startswith("control"):
            info = result["controls"][int(name[-1])]
            charts = info["rows"]
        else:
            trim = int(name[-1])
            charts = {p:data["full"][p][trim:] for p in data["names"]}
        first = charts["E1"]
        simple,lengths = matrix([first])
        begin = monotonic()
        depth,fits,_,_ = scan(simple,lengths,42,False)
        assert np.array_equal(stored[name+"-depth"],depth)
        assert np.array_equal(stored[name+"-fits"],fits)
        assert len(literal(initial(record["best_chart"]),first,*record["best_rule"],42)) == record["maximum"]
        checked += depth.size
        if name.startswith("control"):
            s,u,v = info["rule"]
            q = list(range(P))
            for h in info["warmup"]:
                assert h < info["width"]
                q = q[s:]+q[:s] if h else [q[(j*u+v)%P] for j in range(P)]
            assert q == initial(info["chart"])
            for label,row in charts.items():
                assert literal(q,row,s,u,v,info["width"]) == info["tapes"][label]
                replayed += len(row)
            assert len(record["witnesses"]) == 1 == int(fits.sum())
            fit = record["witnesses"][0]
            assert fit["chart"] == info["chart"] and fit["rule"] == info["rule"]
            assert fit["reserved"] == {p:info["tapes"][p] for p in info["reserve"]}
        print("verified",name,monotonic()-begin,flush=True)
    wide = {}
    for frame in (0,1):
        names = data["names"]
        rows = [data["full"][p][frame:] for p in names]
        forced,lengths = matrix(rows)
        start = monotonic()
        depth,first,best,all_keys = scan(forced,lengths,75,True)
        full = []
        survivors(rows,all_keys,75,full)
        assert len(full) == int(all_keys.sum())
        wide[frame] = dict(per_rule=len(best.flat),full_e1=int(first.sum()),max_first_depth=int(depth.max()),
                           max_cells_on_joint_branch=int(best.max()),passed=full,
                           seconds=monotonic()-start)
        print(frame,wide[frame],flush=True)
    checks = dict(status="PASS",result_sha256=sha(payload),code_sha256=sha(Path(__file__).read_bytes()),
                  plan_sha256=sha((HERE/"WIDE_PLAN.md").read_bytes()),checked_rule_arrays=checked,
                  physical_body_cells=replayed,wide=wide)
    (HERE/"audit.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
    print("verified",checked,replayed,flush=True)


if __name__ == "__main__":
    main()
